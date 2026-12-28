import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from setup_environment import init_profile, install_skills, select_agents

ROOT = Path(__file__).resolve().parents[1]


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = self.base / 'library'
        self.root.mkdir()
        shutil.copytree(ROOT / 'templates', self.root / 'templates')
        (self.root / 'agents').mkdir()
        (self.root / 'agents/example_agent_md.md').write_text('# Example')
        self.source = self.root / 'agents-skills/skills/example-skill'
        self.source.mkdir(parents=True)
        (self.source / 'SKILL.md').write_text('---\nname: example-skill\ndescription: Example\n---\n')
        self.destination = self.base / 'installed'

    def tearDown(self):
        self.temporary.cleanup()

    def test_setup_preserves_existing_private_context(self):
        init_profile(self.root)
        context = self.root / 'profile/personal.md'
        context.write_text('Existing private context')
        self.assertEqual(init_profile(self.root), [])
        self.assertEqual(context.read_text(), 'Existing private context')
        self.assertEqual(context.stat().st_mode & 0o777, 0o600)

    def test_setup_rejects_symlinked_profile(self):
        outside = self.base / 'outside'
        outside.mkdir()
        (self.root / 'profile').symlink_to(outside, target_is_directory=True)
        with self.assertRaises(ValueError):
            init_profile(self.root)
        self.assertEqual(list(outside.iterdir()), [])

    def test_selection_rejects_unknown_role_without_changing_preferences(self):
        init_profile(self.root)
        prefs = self.root / 'profile/preferences.json'
        before = prefs.read_bytes()
        with self.assertRaises(ValueError):
            select_agents(['unknown'], self.root)
        self.assertEqual(prefs.read_bytes(), before)

    def test_selection_removes_routes_to_disabled_roles(self):
        init_profile(self.root)
        prefs = self.root / 'profile/preferences.json'
        data = json.loads(prefs.read_text())
        data['preferred_agents'] = {'planning': 'disabled'}
        prefs.write_text(json.dumps(data))
        select_agents(['example'], self.root)
        self.assertEqual(json.loads(prefs.read_text())['preferred_agents'], {})

    def test_prefer_accepts_a_known_role_in_a_fresh_profile(self):
        result = self.run_prefer('example')
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads((self.root / 'profile/preferences.json').read_text())
        self.assertEqual(data['enabled_agents'], [])
        self.assertEqual(data['preferred_agents'], {'planning': 'example'})

    def test_prefer_rejects_an_unknown_role_in_a_fresh_profile(self):
        result = self.run_prefer('unknown')
        self.assertEqual(result.returncode, 1)
        self.assertIn('must be known and enabled', result.stderr)
        data = json.loads((self.root / 'profile/preferences.json').read_text())
        self.assertEqual(data['preferred_agents'], {})

    def test_prefer_rejects_a_role_excluded_by_selection(self):
        (self.root / 'agents/other_agent_md.md').write_text('# Other')
        select_agents(['other'], self.root)
        prefs = self.root / 'profile/preferences.json'
        before = prefs.read_bytes()
        result = self.run_prefer('example')
        self.assertEqual(result.returncode, 1)
        self.assertIn('must be known and enabled', result.stderr)
        self.assertEqual(prefs.read_bytes(), before)

    def run_prefer(self, agent):
        scripts = self.root / 'scripts'
        scripts.mkdir(exist_ok=True)
        script = shutil.copyfile(ROOT / 'scripts/setup_environment.py', scripts / 'setup_environment.py')
        return subprocess.run(
            [sys.executable, script, 'prefer', 'planning', agent], capture_output=True, text=True,
        )

    def test_dry_run_has_no_destination_effect(self):
        self.assertEqual(install_skills(['example-skill'], self.destination, self.root, dry_run=True), ['example-skill'])
        self.assertFalse(self.destination.exists())

    def test_install_protects_local_changes_and_explicit_replace_refreshes(self):
        install_skills(['example-skill'], self.destination, self.root)
        installed = self.destination / 'example-skill/SKILL.md'
        installed.write_text('Local changes')
        with self.assertRaises(ValueError):
            install_skills(['example-skill'], self.destination, self.root)
        self.assertEqual(installed.read_text(), 'Local changes')
        install_skills(['example-skill'], self.destination, self.root, replace=True)
        self.assertEqual(installed.read_bytes(), (self.source / 'SKILL.md').read_bytes())

    def test_preflight_validates_all_skills_before_installing_any(self):
        with self.assertRaises(ValueError):
            install_skills(['example-skill', 'missing'], self.destination, self.root)
        self.assertFalse(self.destination.exists())

    def test_rejects_traversal_and_source_overlap(self):
        with self.assertRaises(ValueError):
            install_skills(['../example-skill'], self.destination, self.root)
        with self.assertRaises(ValueError):
            install_skills(['example-skill'], self.root / 'agents-skills/skills', self.root)

    def test_rejects_symlinked_skill_destination(self):
        self.destination.mkdir()
        (self.destination / 'example-skill').symlink_to(self.source, target_is_directory=True)
        with self.assertRaises(ValueError):
            install_skills(['example-skill'], self.destination, self.root, replace=True)


if __name__ == '__main__':
    unittest.main()
