#!/usr/bin/env python3
"""Check staged public files without printing private matches or unstaged content."""
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FILES = {'AGENTS.md', 'CLAUDE.md', 'PROJECT_INDEX.md', 'README.md', '.gitignore', '.github/workflows/agent-world-ci.yml'}
PUBLIC_DIRS = {'references', 'templates', 'scripts', 'agents-skills', 'config'}


def public_path(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        return False
    if path.parts[0] == 'profile' or any(part in {'.git', '__pycache__', '.aws', '.codex', '.agents'} for part in path.parts):
        return False
    if path.name.startswith('.env') or path.suffix in {'.pem', '.key', '.pyc', '.pyo'}:
        return False
    is_master_spec = path.parent == PurePosixPath('agents') and path.name.endswith('_agent_md.md')
    return name in PUBLIC_FILES or is_master_spec or path.parts[0] in PUBLIC_DIRS


def git(root, *args, input=None):
    return subprocess.run(['git', '-C', str(root), *args], input=input, capture_output=True, check=True).stdout


def staged_blobs(root):
    entries = []
    for entry in git(root, 'ls-files', '--stage', '-z').split(b'\0'):
        if not entry:
            continue
        metadata, name = entry.split(b'\t', 1)
        mode, oid, stage = metadata.decode().split()
        if stage != '0':
            raise ValueError('Resolve index conflicts before checking privacy')
        entries.append((name.decode(), mode, oid))
    if any(mode == '160000' for _, mode, _ in entries):
        raise ValueError('Public sources must be bundled files, not unreviewed nested repositories')
    request = ''.join(oid + '\n' for _, _, oid in entries).encode()
    stream = git(root, 'cat-file', '--batch', input=request)
    offset = 0
    result = []
    for name, mode, _ in entries:
        end = stream.index(b'\n', offset)
        _, kind, size = stream[offset:end].split()
        if kind != b'blob':
            raise ValueError('Unexpected staged object type')
        offset = end + 1
        data = stream[offset:offset + int(size)]
        offset += int(size) + 1
        result.append((name, mode, data))
    return result


def check_index(root=ROOT):
    entries = staged_blobs(root)
    if not entries:
        return ['No public files staged; stage the reviewed sources before checking.']
    failures = []
    private_values = root / 'profile/private-values.txt'
    literals = [line.encode() for line in private_values.read_text().splitlines() if line.strip() and not line.startswith('#')] if private_values.exists() else []
    # Check the staged ignore rules, not only the working-tree copy.
    if not any(name == '.gitignore' and b'/*' in data and b'profile/' in data for name, _, data in entries):
        failures.append('Stage the public allowlist .gitignore with profile/ excluded.')
    for name, mode, data in entries:
        if not public_path(name):
            failures.append('Private or unexpected staged path: ' + name)
            continue
        if mode == '120000':
            target = data.decode()
            relative = PurePosixPath(name).parent / target
            if not public_path(str(relative)) or target.startswith('/'):
                failures.append('Unsafe staged symlink: ' + name)
        if re.search(rb'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----', data):
            failures.append('Private-key material in staged file: ' + name)
        if any(literal in data for literal in literals):
            failures.append('Private profile literal in staged file: ' + name)
    return failures


def main():
    try:
        failures = check_index()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print('Cannot verify public index: ' + type(exc).__name__, file=sys.stderr)
        return 1
    if failures:
        print('\n'.join(failures))
        return 1
    print('Public index passes path, private-key, and configured private-literal checks.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
