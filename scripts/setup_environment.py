#!/usr/bin/env python3
"""Scaffold private context, select roles, and install explicitly selected bundled skills."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CORE_SKILLS = ['performance-aware-coding', 'untangle-codebase', 'review-and-refine', 'brand-domain-research']


def agents(root=ROOT):
    return sorted(p.stem.removesuffix('_agent_md') for p in (root / 'agents').glob('*_agent_md.md') if p.is_file())


def read_preferences(root=ROOT):
    path = root / 'profile/preferences.json'
    data = json.loads(path.read_text() if path.exists() else (root / 'templates/profile/preferences.json').read_text())
    if not isinstance(data, dict) or data.get('schema_version') != 1:
        raise ValueError('Unsupported preferences schema')
    return data


def write_preferences(data, root=ROOT):
    destination = root / 'profile/preferences.json'
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w', dir=destination.parent, delete=False) as handle:
        temporary = Path(handle.name)
        json.dump(data, handle, indent=2, ensure_ascii=False)
        handle.write('\n')
    try:
        temporary.chmod(0o600)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def init_profile(root=ROOT):
    directory = root / 'profile'
    if directory.is_symlink():
        raise ValueError('Profile directory must not be a symlink')
    directory.mkdir(mode=0o700, exist_ok=True)
    directory.chmod(0o700)
    created = []
    for source in sorted((root / 'templates/profile').iterdir()):
        destination = directory / source.name
        # lexists also protects dangling symlinks from accidental replacement.
        if os.path.lexists(destination):
            continue
        fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'wb') as handle:
            handle.write(source.read_bytes())
        created.append(source.name)
    return created


def select_agents(selected, root=ROOT):
    known = agents(root)
    invalid = set(selected) - set(known)
    if invalid:
        raise ValueError('Unknown agent roles: ' + ', '.join(sorted(invalid)))
    data = read_preferences(root)
    data['enabled_agents'] = list(dict.fromkeys(selected))
    # A preferred route must never silently point to a disabled role.
    data['preferred_agents'] = {key: value for key, value in data.get('preferred_agents', {}).items() if value in selected}
    write_preferences(data, root)


def install_skills(names, destination, root=ROOT, replace=False, dry_run=False):
    source_root = (root / 'agents-skills/skills').resolve()
    destination = Path(destination).expanduser().resolve()
    if destination == root.resolve() or root.resolve() in destination.parents or destination in root.resolve().parents:
        raise ValueError('Skill installation destination must be outside the instruction library')
    if not names:
        raise ValueError('Select at least one skill')
    sources = []
    for name in dict.fromkeys(names):
        if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]*', name):
            raise ValueError('Invalid skill name')
        source = source_root / name
        if source.is_symlink() or not (source / 'SKILL.md').is_file():
            raise ValueError('Unknown or unsafe bundled skill: ' + name)
        if any(path.is_symlink() for path in source.rglob('*')):
            raise ValueError('Skill contains a symlink: ' + name)
        target = destination / name
        if target.is_symlink() or (target.exists() and not target.is_dir()):
            raise ValueError('Unsafe skill destination: ' + name)
        if target.exists() and not replace:
            raise ValueError('Skill exists; use --replace after reviewing local edits: ' + name)
        sources.append(source)
    if dry_run:
        return [p.name for p in sources]
    destination.mkdir(parents=True, exist_ok=True)
    for source in sources:
        target = destination / source.name
        with tempfile.TemporaryDirectory(prefix='.skill-install-', dir=destination) as temporary:
            staged = Path(temporary) / source.name
            shutil.copytree(source, staged, ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git'))
            if target.exists():
                # Preserve the previous installation until the staged copy is complete.
                backup = Path(temporary) / 'previous'
                target.rename(backup)
                try:
                    staged.rename(target)
                except OSError:
                    backup.rename(target)
                    raise
            else:
                staged.rename(target)
    return [p.name for p in sources]


def target_directory(target):
    home = Path.home()
    return {
        'codex': Path(os.environ.get('CODEX_HOME', str(home / '.codex'))) / 'skills',
        'claude': Path(os.environ.get('CLAUDE_CONFIG_DIR', str(home / '.claude'))) / 'skills',
        'antigravity': home / '.gemini/config/skills',
        'agents': home / '.agents/skills',
    }[target]


def main():
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'update':
        if __package__:
            from .managed_update import main as update_main
        else:
            from managed_update import main as update_main
        raise SystemExit(update_main(sys.argv[2:], ROOT))
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    init = sub.add_parser('init', help='Create missing private profile files without overwriting')
    init.add_argument('--interactive', action='store_true')
    init.add_argument('--no-update', action='store_true', help='Skip the managed checkout update for this initialization')
    sub.add_parser('update', help='Manage opt-in Git updates and pre-session host launch')
    sub.add_parser('list', help='List public agent IDs and bundled skill IDs')
    select = sub.add_parser('select', help='Save enabled agent IDs in the private preferences file')
    select.add_argument('agents', nargs='+', help='Agent IDs, or all')
    prefer = sub.add_parser('prefer', help='Route a task/domain label to an enabled agent')
    prefer.add_argument('domain')
    prefer.add_argument('agent')
    skills = sub.add_parser('skills', help='Install selected skills; existing destinations are protected')
    skills.add_argument('--target', choices=['codex', 'claude', 'antigravity', 'agents'], default='codex')
    skills.add_argument('--dest', type=Path, help='Explicit installation directory')
    skills.add_argument('--skill', action='append', dest='skills')
    skills.add_argument('--all', action='store_true', help='Install all bundled skills')
    skills.add_argument('--replace', action='store_true')
    skills.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'list':
            print('Agent IDs:\n' + '\n'.join(agents()))
            print('\nBundled skills:\n' + '\n'.join(sorted(p.name for p in (ROOT / 'agents-skills/skills').iterdir() if (p / 'SKILL.md').is_file())))
        elif args.command == 'init':
            if not args.no_update:
                if __package__:
                    from .managed_update import initialize, should_check_on_init
                else:
                    from managed_update import initialize, should_check_on_init
                if should_check_on_init(ROOT):
                    raise SystemExit(initialize(ROOT, ['--interactive'] if args.interactive else []))
            created = init_profile()
            print(f'Private profile ready ({len(created)} files created; existing files preserved).')
            if args.interactive:
                data = read_preferences()
                name = input('Preferred name (blank to leave unchanged): ').strip()
                timezone = input('Timezone, e.g. Area/City (blank to leave unchanged): ').strip()
                personal = input('Current personal goal (blank to leave unchanged): ').strip()
                business = input('Current business goal (blank to leave unchanged): ').strip()
                writing = input('Writing/working preferences (blank to leave unchanged): ').strip()
                selected = input('Enabled agent IDs, comma-separated (blank keeps current; all enables all): ').strip()
                if selected:
                    ids = agents() if selected == 'all' else [item.strip() for item in selected.split(',')]
                    if set(ids) - set(agents()):
                        raise ValueError('Unknown agent selection; use the list command')
                    data['enabled_agents'] = list(dict.fromkeys(ids))
                    data['preferred_agents'] = {k: v for k, v in data.get('preferred_agents', {}).items() if v in ids}
                if timezone:
                    from zoneinfo import ZoneInfo
                    ZoneInfo(timezone)
                    data['timezone'] = timezone
                if writing:
                    data['writing_preferences'] = writing
                # Persist only after validating the interactive answers.
                if name:
                    with (ROOT / 'profile/personal.md').open('a') as handle:
                        handle.write('\n- Preferred name update: ' + name + '\n')
                if personal or business:
                    with (ROOT / 'profile/goals.md').open('a') as handle:
                        handle.write('\n## Setup goal updates\n')
                        if personal:
                            handle.write('\n- Personal: ' + personal + '\n')
                        if business:
                            handle.write('\n- Business: ' + business + '\n')
                write_preferences(data)
                print('Private context and preferences saved. Edit profile/agent-overrides.md for role-specific tweaks.')
        elif args.command == 'select':
            init_profile()
            select_agents(agents() if args.agents == ['all'] else args.agents)
            print('Enabled agent selection saved privately.')
        elif args.command == 'prefer':
            init_profile()
            data = read_preferences()
            enabled = data.get('enabled_agents', [])
            if args.agent not in agents() or (enabled and args.agent not in enabled):
                raise ValueError('Preferred agent must be known and enabled; run select first')
            data['preferred_agents'][args.domain] = args.agent
            write_preferences(data)
            print('Preferred route saved privately.')
        elif args.command == 'skills':
            if args.all and args.skills:
                raise ValueError('Choose --all or --skill, not both')
            names = sorted(p.name for p in (ROOT / 'agents-skills/skills').iterdir() if (p / 'SKILL.md').is_file()) if args.all else args.skills
            if names is None:
                names = read_preferences().get('skills', CORE_SKILLS)
            installed = install_skills(names, args.dest or target_directory(args.target), replace=args.replace, dry_run=args.dry_run)
            print(('Would install: ' if args.dry_run else 'Installed: ') + ', '.join(installed))
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f'Setup failed: {exc}\n')


if __name__ == '__main__':
    main()
