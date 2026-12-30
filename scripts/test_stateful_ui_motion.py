"""Verify skill packaging and routing; do not imply product UI runtime validation."""
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = "stateful-ui-motion"
RELATIVE = Path("agents-skills/skills") / SKILL


class StatefulMotionSkillTests(unittest.TestCase):
    def test_cli_lists_and_installs_selected_skill_in_isolation(self):
        command = [sys.executable, str(ROOT / "scripts/setup_environment.py")]
        listing = subprocess.run(command + ["list"], capture_output=True, text=True, check=True)
        self.assertIn(SKILL, listing.stdout.splitlines())
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "skills"
            subprocess.run(command + ["skills", "--skill", SKILL, "--dest", str(destination)], check=True,
                           capture_output=True, text=True)
            for path in ("SKILL.md", "references/evaluation-cases.md"):
                self.assertEqual((destination / SKILL / path).read_bytes(),
                                 (ROOT / RELATIVE / path).read_bytes())

    def test_roles_route_to_local_skill(self):
        for role in ("frontend_engineer", "ui_ux_designer", "flutter", "react_native", "graphics_designer"):
            with self.subTest(role=role):
                document = ROOT / "agents" / (role + "_agent_md.md")
                self.assertIn("../" + RELATIVE.as_posix() + "/SKILL.md", document.read_text())

    def test_evaluation_case_ids_are_unique_and_present(self):
        document = (ROOT / RELATIVE / "references/evaluation-cases.md").read_text()
        cases = re.findall(r"^\| (M\d{2}) \|", document, re.MULTILINE)
        self.assertEqual(cases, [f"M{index:02d}" for index in range(1, 12)])


if __name__ == "__main__":
    unittest.main()
