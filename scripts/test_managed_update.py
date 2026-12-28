import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from managed_update import Git, check, session_lock

ROOT = Path(__file__).resolve().parents[1]


class ManagedUpdateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.remote = self.base / 'remote.git'
        self.writer = self.base / 'source'
        self.repo = self.base / 'managed'
        self.git(self.base, 'init', '--bare', '--initial-branch=main', str(self.remote))
        self.git(self.base, 'clone', str(self.remote), str(self.writer))
        self.identity(self.writer)
        shutil.copy(ROOT / '.gitignore', self.writer)
        with (self.writer / '.gitignore').open('a') as f:
            f.write('\n/scripts/local-note.txt\n')
        (self.writer / 'AGENTS.md').write_text('initial\n')
        (self.writer / 'scripts').mkdir()
        for filename in ('setup_environment.py', 'managed_update.py', 'check_public_index.py'):
            shutil.copy(ROOT / 'scripts' / filename, self.writer / 'scripts')
        shutil.copytree(ROOT / 'templates', self.writer / 'templates')
        (self.writer / 'agents-skills/skills/example').mkdir(parents=True)
        (self.writer / 'agents-skills/skills/example/SKILL.md').write_text('old skill')
        self.commit(self.writer)
        self.git(self.writer, 'push', 'origin', 'main')
        self.git(self.base, 'clone', str(self.remote), str(self.repo))
        self.identity(self.repo)
        self.base_sha = self.head()
        self.run_cli('update', 'enable', '--remote', 'origin', '--branch', 'main', '--url', str(self.remote))
        (self.repo / 'profile').mkdir()
        (self.repo / 'profile/preferences.json').write_text('private-custom-value')
        self.external = self.base / 'external-skills'
        self.external.mkdir()
        (self.external / 'SKILL.md').write_text('custom installed copy')

    def tearDown(self):
        self.temp.cleanup()

    def git(self, directory, *args):
        return subprocess.run(['git', '-C', str(directory), *args], check=True, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()

    def identity(self, directory):
        self.git(directory, 'config', 'user.email', 'fixture@example.invalid')
        self.git(directory, 'config', 'user.name', 'Fixture')

    def commit(self, directory):
        self.git(directory, 'add', '--all')
        self.git(directory, 'commit', '-m', 'fixture')

    def head(self):
        return self.git(self.repo, 'rev-parse', 'HEAD')

    def advance(self, path='AGENTS.md', content='updated\n', force_add=False):
        p = self.writer / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        if force_add:
            self.git(self.writer, 'add', '-f', path)
        self.commit(self.writer)
        self.git(self.writer, 'push', 'origin', 'main')
        return self.git(self.writer, 'rev-parse', 'HEAD')

    def run_cli(self, *args, expected=0, env=None):
        r = subprocess.run([sys.executable, str(self.repo / 'scripts/setup_environment.py'), *args],
                           cwd=self.base, text=True, capture_output=True, env=env, timeout=10)
        self.assertEqual(r.returncode, expected, r.stdout + r.stderr)
        return json.loads(r.stdout.splitlines()[0]), r.stdout

    def test_update_and_noop_preserve_profile_and_installed_copy(self):
        tip = self.advance('agents-skills/skills/example/SKILL.md', 'new skill')
        report, _ = self.run_cli('update', 'check')
        self.assertEqual(report['status'], 'updated')
        self.assertEqual((report['before'], report['after']), (self.base_sha, tip))
        self.assertEqual(self.head(), tip)
        self.assertEqual((self.repo / 'profile/preferences.json').read_text(), 'private-custom-value')
        self.assertEqual((self.external / 'SKILL.md').read_text(), 'custom installed copy')
        self.assertEqual((self.repo / 'agents-skills/skills/example/SKILL.md').read_text(), 'new skill')
        report, _ = self.run_cli('update', 'check')
        self.assertEqual(report['status'], 'up_to_date')

    def test_dirty_tracked_and_untracked(self):
        self.advance()
        (self.repo / 'AGENTS.md').write_text('local custom')
        self.assertEqual(check(self.repo)['status'], 'skipped_dirty')
        self.assertEqual((self.repo / 'AGENTS.md').read_text(), 'local custom')
        self.git(self.repo, 'restore', 'AGENTS.md')
        (self.repo / 'scripts/untracked-note.txt').write_text('local')
        self.assertEqual(check(self.repo)['status'], 'skipped_dirty')
        self.assertEqual(self.head(), self.base_sha)

    def test_diverged_and_ahead(self):
        (self.repo / 'AGENTS.md').write_text('local commit')
        self.commit(self.repo)
        local = self.head()
        self.assertEqual(check(self.repo)['status'], 'skipped_diverged')
        self.advance()
        self.assertEqual(check(self.repo)['status'], 'skipped_diverged')
        self.assertEqual(self.head(), local)

    def test_offline(self):
        self.remote.rename(self.base / 'offline')
        status, _ = self.run_cli('update', 'check', expected=1)
        self.assertEqual(status['status'], 'unavailable')
        self.assertEqual(self.head(), self.base_sha)

    def test_remote_replacement_and_wrong_branch(self):
        self.advance()
        self.git(self.repo, 'remote', 'set-url', 'origin', str(self.base / 'untrusted.git'))
        self.assertEqual(check(self.repo)['status'], 'unavailable')
        self.git(self.repo, 'remote', 'set-url', 'origin', str(self.remote))
        self.git(self.repo, 'switch', '-c', 'feature')
        self.assertEqual(check(self.repo)['status'], 'skipped_branch')
        self.assertEqual(self.head(), self.base_sha)

    def test_refuses_url_rewrite_and_detached_head(self):
        self.advance()
        self.git(self.repo, 'config', f'url.{self.base / "other.git"}.insteadOf', str(self.remote))
        self.assertEqual(check(self.repo)['status'], 'unavailable')
        self.git(self.repo, 'config', '--unset', f'url.{self.base / "other.git"}.insteadOf')
        self.git(self.repo, 'checkout', '--detach', self.base_sha)
        self.assertEqual(check(self.repo)['status'], 'skipped_branch')
        self.assertEqual(self.head(), self.base_sha)

    def test_refuses_hidden_index_changes_and_expired_budget(self):
        self.advance()
        self.git(self.repo, 'update-index', '--assume-unchanged', 'AGENTS.md')
        (self.repo / 'AGENTS.md').write_text('private local edit')
        self.assertEqual(check(self.repo)['status'], 'skipped_index_flags')
        self.assertEqual((self.repo / 'AGENTS.md').read_text(), 'private local edit')
        self.assertEqual(check(self.repo, seconds=0)['status'], 'unavailable')

    def test_malformed_config_does_not_fetch(self):
        self.advance()
        (self.repo / '.git/agent-world-update.json').write_text('{invalid')
        self.assertEqual(check(self.repo)['status'], 'unavailable')
        self.assertEqual(self.head(), self.base_sha)

    def test_concurrency(self):
        with session_lock(Git(self.repo).verify_root()):
            status, _ = self.run_cli('update', 'check', expected=2)
            self.assertEqual(status['status'], 'busy')
            status, _ = self.run_cli('update', 'launch', 'codex', expected=2)
            self.assertEqual(status['status'], 'busy')

    def test_disable_and_session_override(self):
        self.advance()
        self.run_cli('update', 'disable')
        self.assertEqual(check(self.repo)['status'], 'disabled')
        self.assertEqual(self.head(), self.base_sha)
        self.run_cli('update', 'enable', '--remote', 'origin', '--branch', 'main', '--url', str(self.remote))
        self.assertEqual(check(self.repo, disabled=True)['status'], 'disabled')

    def test_private_paths_refused(self):
        self.advance('profile/preferences.json', 'bad upstream', force_add=True)
        self.assertEqual(check(self.repo)['status'], 'skipped_unsafe_paths')
        self.assertEqual((self.repo / 'profile/preferences.json').read_text(), 'private-custom-value')

    def test_reviewed_ci_workflow_is_allowed(self):
        tip = self.advance('.github/workflows/agent-world-ci.yml', 'name: reviewed CI\n')
        self.assertEqual(check(self.repo)['status'], 'updated')
        self.assertEqual(self.head(), tip)

    def test_incoming_allowlist_cannot_authorize_its_own_new_paths(self):
        allowlist = self.writer / 'scripts/check_public_index.py'
        with allowlist.open('a') as f:
            f.write("\nPUBLIC_FILES.add('.github/workflows/unreviewed.yml')\n")
        self.advance('.github/workflows/unreviewed.yml', 'name: unreviewed CI\n', force_add=True)
        result = check(self.repo)
        self.assertEqual(result['status'], 'skipped_unsafe_paths')
        self.assertIn('review the allowlist', result['reason'])
        self.assertEqual(self.head(), self.base_sha)
        self.assertFalse((self.repo / '.github/workflows/unreviewed.yml').exists())
        self.assertEqual((self.repo / 'scripts/check_public_index.py').read_bytes(),
                         (ROOT / 'scripts/check_public_index.py').read_bytes())

    def test_rename_from_unmanaged_path_refused(self):
        # Model an older checkout with a tracked unmanaged file without touching private data.
        tip = self.advance('.github/private.txt', 'fixture only\n', force_add=True)
        self.git(self.repo, 'pull', '--ff-only', 'origin', 'main')
        self.assertEqual(self.head(), tip)
        (self.writer / 'scripts/renamed-note.txt').parent.mkdir(exist_ok=True)
        self.git(self.writer, 'mv', '.github/private.txt', 'scripts/renamed-note.txt')
        self.commit(self.writer)
        self.git(self.writer, 'push', 'origin', 'main')
        self.assertEqual(check(self.repo)['status'], 'skipped_unsafe_paths')
        self.assertEqual(self.head(), tip)
        self.assertTrue((self.repo / '.github/private.txt').exists())

    def test_ignored_custom_collision_refused(self):
        (self.repo / 'scripts/local-note.txt').write_text('local note')
        self.advance('scripts/local-note.txt', 'upstream note', force_add=True)
        self.assertEqual(check(self.repo)['status'], 'blocked_merge')
        self.assertEqual((self.repo / 'scripts/local-note.txt').read_text(), 'local note')
        self.assertEqual(self.head(), self.base_sha)

    def test_init_checks_before_profile_setup(self):
        tip = self.advance()
        result, output = self.run_cli('init')
        self.assertEqual(result['status'], 'updated')
        self.assertEqual(self.head(), tip)
        self.assertIn('Private profile ready', output)
        self.assertEqual((self.repo / 'profile/preferences.json').read_text(), 'private-custom-value')

    def test_package_module_update_entrypoint_uses_installed_allowlist(self):
        tip = self.advance()
        command = [sys.executable, '-m', 'scripts.setup_environment', 'update']
        status = subprocess.run([*command, 'status'], cwd=self.repo,
                                capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(status.stdout)['status'], 'enabled')
        updated = subprocess.run([*command, 'check'], cwd=self.repo,
                                 capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(updated.stdout)['status'], 'updated')
        self.assertEqual(self.head(), tip)

    def test_init_skips_lock_and_json_when_updates_disabled(self):
        self.advance()
        self.run_cli('update', 'disable')
        with session_lock(Git(self.repo).verify_root()):
            r = subprocess.run(
                [sys.executable, str(self.repo / 'scripts/setup_environment.py'), 'init'],
                capture_output=True, text=True, check=False,
            )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith('Private profile ready'), r.stdout)
        self.assertEqual(self.head(), self.base_sha)

    @unittest.skipIf(os.name == 'nt', 'POSIX executable fixture')
    def test_launch_starts_host_after_update_and_holds_lock(self):
        tip = self.advance()
        bin_dir = self.base / 'bin'
        bin_dir.mkdir()
        host = bin_dir / 'codex'
        host.write_text('#!' + sys.executable + '\n' +
                        'import json,subprocess,sys\n' +
                        f'cmd={repr([sys.executable, str(self.repo / "scripts/setup_environment.py"), "update", "check"])}\n' +
                        'r=subprocess.run(cmd,capture_output=True,text=True)\n' +
                        'assert r.returncode == 2 and json.loads(r.stdout)["status"] == "busy"\n' +
                        f'assert open({repr(str(self.repo / "AGENTS.md"))}).read()=="updated\\n"\n' +
                        'print("HOST:" + ",".join(sys.argv[1:]))\n')
        host.chmod(0o700)
        env = os.environ.copy()
        env['PATH'] = str(bin_dir) + os.pathsep + env['PATH']
        result, output = self.run_cli('update', 'launch', 'codex', '--example', 'value', env=env)
        self.assertEqual(result['status'], 'updated')
        self.assertEqual(self.head(), tip)
        self.assertIn('HOST:--example,value', output)
        result, output = self.run_cli('update', 'launch', 'codex', '--', '--flag', 'ok', env=env)
        self.assertEqual(result['status'], 'up_to_date')
        self.assertIn('HOST:--flag,ok', output)
        result, output = self.run_cli('update', 'launch', 'codex', env=env)
        self.assertEqual(result['status'], 'up_to_date')
        self.assertIn('HOST:', output)
        self.remote.rename(self.base / 'offline')
        result, output = self.run_cli('update', 'launch', 'codex', env=env)
        self.assertEqual(result['status'], 'unavailable')
        self.assertIn('HOST:', output)
        self.assertEqual(self.head(), tip)



if __name__ == '__main__':
    unittest.main()
