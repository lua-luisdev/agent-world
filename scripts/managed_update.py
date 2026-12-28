#!/usr/bin/env python3
"""Opt-in checkout updater; never mutates an already running managed session."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'agent-world-update.json'
LOCK = 'agent-world-session.lock'
REF = 'refs/agent-world-updater/remote-tip'
HOSTS = ('codex', 'claude')


class UpdateError(Exception):
    pass


class Busy(UpdateError):
    pass


class Git:
    def __init__(self, root, seconds=30):
        self.root = Path(root).resolve()
        self.deadline = time.monotonic() + seconds

    def run(self, *args, allowed=(0,), raw=False):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise UpdateError('operation timed out')
        env = os.environ.copy()
        # Do not inherit overrides that redirect Git into another checkout.
        for key in list(env):
            if key in {'GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR',
                       'GIT_NAMESPACE', 'GIT_OBJECT_DIRECTORY', 'GIT_ALTERNATE_OBJECT_DIRECTORIES',
                       'GIT_CONFIG_COUNT', 'GIT_CONFIG_PARAMETERS'} or key.startswith(('GIT_CONFIG_KEY_', 'GIT_CONFIG_VALUE_')):
                env.pop(key)
        env['GIT_TERMINAL_PROMPT'] = '0'
        env['GIT_ASKPASS'] = ''
        env['GIT_OPTIONAL_LOCKS'] = '0'
        try:
            result = subprocess.run(['git', '-C', str(self.root), '-c', 'core.hooksPath=/dev/null',
                                     '-c', 'protocol.ext.allow=never', '-c', 'core.fsmonitor=false',
                                     '-c', 'http.followRedirects=false', '-c', 'submodule.recurse=false',
                                     *args], capture_output=True, text=True, env=env,
                                    timeout=remaining)
        except subprocess.TimeoutExpired:
            raise UpdateError('operation timed out; inspect checkout before retrying') from None
        except OSError:
            raise UpdateError('Git unavailable') from None
        if result.returncode not in allowed:
            raise UpdateError(f'Git {args[0]} failed (exit {result.returncode})')
        return result.returncode, result.stdout if raw else result.stdout.strip()

    def verify_root(self):
        _, top = self.run('rev-parse', '--show-toplevel')
        _, gitdir = self.run('rev-parse', '--absolute-git-dir')
        local = self.root / '.git'
        if Path(top).resolve() != self.root or Path(gitdir) != local or local.is_symlink() or not local.is_dir():
            raise UpdateError('not a standalone Agent World checkout')
        if not (self.root / 'AGENTS.md').is_file() or not (self.root / 'scripts/setup_environment.py').is_file():
            raise UpdateError('not an Agent World library')
        return local

    def head(self):
        return self.run('rev-parse', '--verify', 'HEAD')[1]


@contextmanager
def session_lock(gitdir):
    path = gitdir / LOCK
    if path.is_symlink():
        raise UpdateError('unsafe session lock path')
    with path.open('a+b') as handle:
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            try:
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                raise Busy('another managed update/session is active') from None
        else:
            import fcntl
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise Busy('another managed update/session is active') from None
        try:
            yield
        finally:
            if os.name == 'nt':
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def read_config(gitdir):
    path = gitdir / CONFIG
    if path.is_symlink():
        raise UpdateError('unsafe update configuration path')
    if not path.exists():
        return None
    try:
        config = json.loads(path.read_text())
    except (OSError, ValueError):
        raise UpdateError('invalid update configuration') from None
    if not isinstance(config, dict) or config.get('schema') != 1 or not isinstance(config.get('enabled'), bool):
        raise UpdateError('invalid update configuration')
    return config


def save_config(gitdir, config):
    if (gitdir / CONFIG).is_symlink():
        raise UpdateError('unsafe update configuration path')
    with tempfile.NamedTemporaryFile(mode='w', dir=gitdir, delete=False) as f:
        temporary = Path(f.name)
        json.dump(config, f)
    try:
        temporary.replace(gitdir / CONFIG)
    finally:
        temporary.unlink(missing_ok=True)


def verified_url(git, remote, url):
    if not isinstance(remote, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]*', remote):
        raise UpdateError('invalid configured remote')
    if not isinstance(url, str) or not (re.fullmatch(r'https://[^/@\s]+/[^\s?#]+', url) or Path(url).is_absolute()):
        raise UpdateError('trusted URL must be an HTTPS URL without credentials or an absolute local repository')
    _, configured = git.run('config', '--local', '--get-all', f'remote.{remote}.url')
    _, urls = git.run('remote', 'get-url', '--all', remote)
    if configured.splitlines() != [url] or urls.splitlines() != [url]:
        raise UpdateError('configured remote URL changed or has multiple URLs')
    return url


def configuration(git, remote, branch, url):
    if branch not in ('main', 'master'):
        raise UpdateError('only explicitly approved main/master branch is supported')
    verified_url(git, remote, url)
    return {'schema': 1, 'enabled': True, 'remote': remote, 'branch': branch, 'url': url}


def report(status, before=None, after=None, reason=None):
    return {'status': status, 'before': before, 'after': after or before, 'reason': reason}


def check_locked(git, gitdir, disabled=False):
    before = None
    try:
        before = git.head()
        config = read_config(gitdir)
        if disabled or not config or not config['enabled']:
            return report('disabled', before)
        branch = config.get('branch')
        if branch not in ('main', 'master'):
            raise UpdateError('invalid configured branch')
        url = verified_url(git, config.get('remote'), config.get('url'))
        status, active = git.run('symbolic-ref', '--quiet', '--short', 'HEAD', allowed=(0, 1))
        if status or active != branch:
            return report('skipped_branch', before, reason='approved branch is not checked out')
        if any((gitdir / marker).exists() for marker in ('MERGE_HEAD', 'CHERRY_PICK_HEAD', 'REVERT_HEAD',
                                                        'rebase-merge', 'rebase-apply', 'BISECT_LOG', 'sequencer')):
            return report('skipped_operation', before, reason='another Git operation is pending')
        if git.run('status', '--porcelain=v1', '--untracked-files=all')[1]:
            return report('skipped_dirty', before, reason='tracked or untracked changes preserved')
        if any(line[:1].islower() or line.startswith('S ') for line in git.run('ls-files', '-v')[1].splitlines()):
            return report('skipped_index_flags', before, reason='assume-unchanged or skip-worktree flags are active')
        # Use the pinned URL, not remote fetch refspecs, and a dedicated ref.
        # No recursive fetch, tags, FETCH_HEAD changes, or forced ref updates.
        protocol = 'file' if Path(url).is_absolute() else 'https'
        git.run('-c', f'protocol.{protocol}.allow=always', 'fetch', '--no-tags', '--no-recurse-submodules',
                '--no-write-fetch-head', '--', url, f'refs/heads/{branch}:{REF}')
        tip = git.run('rev-parse', '--verify', REF + '^{commit}')[1]
        if tip == before:
            return report('up_to_date', before)
        if git.run('merge-base', '--is-ancestor', before, tip, allowed=(0, 1))[0]:
            return report('skipped_diverged', before, reason='local history cannot fast-forward')
        # Protect private and non-library paths even if an upstream commit tracks them.
        try:
            from check_public_index import public_path
        except ModuleNotFoundError:
            from scripts.check_public_index import public_path
        # Use only the installed allowlist; incoming code cannot expand its own authority.
        # Disable rename detection so both the old and new paths are validated.
        paths = {p for p in git.run('diff', '--no-renames', '--name-only', '-z', before, tip, raw=True)[1].split('\0') if p}
        if any(not public_path(path) for path in paths):
            return report('skipped_unsafe_paths', before,
                          reason='incoming changes touch private/unmanaged paths; review the allowlist and update manually')
        # Changed files must remain ordinary source files (no new symlinks/gitlinks).
        for entry in git.run('ls-tree', '-r', '-z', tip, raw=True)[1].split('\0'):
            if not entry:
                continue
            metadata, name = entry.split('\t', 1)
            if name in paths and metadata.split()[0] not in ('100644', '100755'):
                return report('skipped_unsafe_paths', before, reason='incoming path has unsafe object mode')
        # Recheck branch, HEAD, and worktree after the network request.
        if git.head() != before or git.run('symbolic-ref', '--quiet', '--short', 'HEAD', allowed=(0, 1))[1] != branch or \
                git.run('status', '--porcelain=v1', '--untracked-files=all')[1]:
            return report('skipped_changed', before, reason='checkout changed during fetch')
        try:
            git.run('-c', 'merge.autoStash=false', 'merge', '--ff-only', '--no-overwrite-ignore', '--no-edit', tip)
            after = git.head()
            if after != tip:
                raise UpdateError('unexpected updated HEAD')
        except UpdateError:
            return report('blocked_merge', before, reason='fast-forward did not verify; inspect checkout before launching')
        return report('updated', before, after)
    except (UpdateError, OSError) as exc:
        # Do not echo remote command stderr, config contents, or credentials.
        return report('unavailable', before, reason=str(exc) if isinstance(exc, UpdateError) else 'local IO failed')


def check(root=ROOT, disabled=False, seconds=30):
    git = Git(root, seconds)
    try:
        gitdir = git.verify_root()
        with session_lock(gitdir):
            return check_locked(git, gitdir, disabled)
    except Busy as exc:
        return report('busy', reason=str(exc))
    except (UpdateError, OSError) as exc:
        return report('unavailable', reason=str(exc) if isinstance(exc, UpdateError) else 'local IO failed')


def should_check_on_init(root=ROOT):
    """Return True only when managed updates are enabled or config requires validation."""
    gitdir = Path(root) / '.git'
    path = gitdir / CONFIG
    if not path.exists() and not path.is_symlink():
        return False
    if gitdir.is_symlink() or not gitdir.is_dir():
        return True
    try:
        config = read_config(gitdir)
    except UpdateError:
        return True
    return bool(config and config['enabled'])


def initialize(root, argv):
    """Reload the initializer from disk after checking, keeping the session lock."""
    git = Git(root)
    try:
        gitdir = git.verify_root()
        with session_lock(gitdir):
            result = check_locked(git, gitdir)
            print(json.dumps(result), flush=True)
            if result['status'] == 'blocked_merge':
                return 1
            return subprocess.run([sys.executable, str(Path(root) / 'scripts/setup_environment.py'),
                                   'init', '--no-update', *argv]).returncode
    except Busy as exc:
        print(json.dumps(report('busy', reason=str(exc))))
        return 2
    except (UpdateError, OSError):
        print(json.dumps(report('unavailable', reason='cannot lock initializer')))
        return 1


def main(argv=None, root=ROOT):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    enable = sub.add_parser('enable', help='Pin trusted remote URL and main branch explicitly')
    enable.add_argument('--remote', required=True)
    enable.add_argument('--branch', required=True, choices=('main', 'master'))
    enable.add_argument('--url', required=True)
    sub.add_parser('disable', help='Opt out of automatic checks')
    sub.add_parser('status', help='Show local configuration state and current revision (no network)')
    sub.add_parser('check', help='Run an enabled repository check before opening the host')
    launch = sub.add_parser('launch', help='Check and launch a managed CLI session')
    launch.add_argument('--no-update', action='store_true', help='Skip network check for this session')
    launch.add_argument('host', choices=HOSTS)
    launch.add_argument('host_args', nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    git = Git(root)
    try:
        gitdir = git.verify_root()
        with session_lock(gitdir):
            if args.command == 'enable':
                save_config(gitdir, configuration(git, args.remote, args.branch, args.url))
                print(json.dumps(report('enabled', git.head())))
            elif args.command == 'disable':
                config = read_config(gitdir) or {'schema': 1}
                save_config(gitdir, dict(config, enabled=False))
                print(json.dumps(report('disabled', git.head())))
            elif args.command == 'status':
                config = read_config(gitdir)
                print(json.dumps(report('enabled' if config and config['enabled'] else 'disabled', git.head())))
            else:
                result = check_locked(git, gitdir, getattr(args, 'no_update', False))
                print(json.dumps(result), flush=True)
                if args.command == 'launch':
                    if result['status'] == 'blocked_merge':
                        return 1
                    # Session lock remains held until the child exits. Never run a shell.
                    # Launch in caller's current project; do not write project settings.
                    try:
                        host_args = args.host_args[1:] if args.host_args[:1] == ['--'] else args.host_args
                        return subprocess.run([args.host, *host_args]).returncode
                    except OSError:
                        print('Managed host executable unavailable.', file=sys.stderr)
                        return 1
                return 0 if result['status'] not in ('unavailable', 'blocked_merge') else 1
    except Busy as exc:
        print(json.dumps(report('busy', reason=str(exc))))
        return 2
    except (UpdateError, OSError) as exc:
        print(json.dumps(report('unavailable', reason=str(exc) if isinstance(exc, UpdateError) else 'local IO failed')))
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
