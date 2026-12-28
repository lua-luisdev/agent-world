from pathlib import Path
import subprocess
import tempfile
import unittest

from check_public_index import check_index, public_path


class PublicIndexTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.git('init', '-q')
        (self.root / '.gitignore').write_text('/*\n!/.gitignore\n!/README.md\nprofile/\n')
        (self.root / 'README.md').write_text('Reusable instructions')
        self.git('add', '.gitignore', 'README.md')

    def tearDown(self):
        self.temporary.cleanup()

    def git(self, *args):
        subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True)

    def test_public_profile_templates_are_allowed_but_private_profiles_are_not(self):
        self.assertTrue(public_path("templates/profile/preferences.json"))
        self.assertFalse(public_path("profile/preferences.json"))

    def test_only_the_reviewed_ci_workflow_is_public(self):
        self.assertTrue(public_path('.github/workflows/agent-world-ci.yml'))
        self.assertFalse(public_path('.github/workflows/other.yml'))
        self.assertFalse(public_path('.github/private.txt'))

    def test_clean_public_index_passes(self):
        self.assertEqual(check_index(self.root), [])

    def test_agent_specs_are_allowed_and_local_notes_are_excluded(self):
        self.assertTrue(public_path('agents/example_agent_md.md'))
        self.assertFalse(public_path('agents/review.md'))
        self.assertFalse(public_path('example_agent_md.md'))
        self.assertFalse(public_path('docs/review.md'))

    def test_force_staged_profile_is_rejected(self):
        private = self.root / 'profile'
        private.mkdir()
        (private / 'personal.md').write_text('Private context')
        self.git('add', '-f', 'profile/personal.md')
        self.assertTrue(any('Private or unexpected staged path' in failure for failure in check_index(self.root)))

    def test_checks_staged_content_instead_of_unstaged_repair(self):
        private = self.root / 'profile'
        private.mkdir()
        (private / 'private-values.txt').write_text('unique-private-marker\n')
        (self.root / 'README.md').write_text('unique-private-marker')
        self.git('add', 'README.md')
        (self.root / 'README.md').write_text('Repaired only in working tree')
        failures = check_index(self.root)
        self.assertTrue(any('Private profile literal' in failure for failure in failures))
        self.assertFalse(any('unique-private-marker' in failure for failure in failures))

    def test_rejects_private_key_material(self):
        (self.root / 'README.md').write_text('-----BEGIN ' + 'PRIVATE KEY-----\nexample')
        self.git('add', 'README.md')
        self.assertTrue(any('Private-key material' in failure for failure in check_index(self.root)))

    def test_rejects_unsafe_staged_symlink(self):
        (self.root / 'README.md').unlink()
        (self.root / 'README.md').symlink_to('/outside/private')
        self.git('add', 'README.md')
        self.assertTrue(any('Unsafe staged symlink' in failure for failure in check_index(self.root)))


if __name__ == '__main__':
    unittest.main()
