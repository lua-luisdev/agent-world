"""Structural regression tests for the original video style reference."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "agents-skills/skills/video-production/references/style-catalog.md"


class VideoStyleCatalogTests(unittest.TestCase):
    def test_catalog_has_unique_well_formed_treatments(self):
        catalog = REF.read_text(encoding="utf-8")
        table = catalog.split("## Select a treatment by purpose", 1)[1].split(
            "## Plan, audition and keep", 1
        )[0]
        rows = [line for line in table.splitlines() if line.startswith("| `")]
        ids = []
        for row in rows:
            columns = [cell.strip() for cell in row.strip("|").split("|")]
            self.assertEqual(len(columns), 4)
            self.assertTrue(all(columns))
            self.assertRegex(columns[0], r"^`[a-z]+(?:-[a-z]+)*`$")
            ids.append(columns[0].strip("`"))
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 8)
        self.assertTrue({"kinetic-concept", "evidence-grid", "diagram-flow",
                         "product-guided", "brand-editorial", "illustrated-story"}.issubset(ids))

    def test_worked_examples_reference_known_styles(self):
        catalog = REF.read_text(encoding="utf-8")
        ids = set(re.findall(r"^\| `([a-z-]+)` \|", catalog, re.M))
        examples = catalog.split("## Example choices", 1)[1].split(
            "## Rights and runtime boundaries", 1
        )[0]
        rows = [line for line in examples.splitlines() if line.startswith("| ") and "`" in line]
        self.assertGreaterEqual(len(rows), 4)
        for row in rows:
            columns = [cell.strip() for cell in row.strip("|").split("|")]
            self.assertEqual(len(columns), 3)
            names = re.findall(r"`([a-z-]+)`", columns[1])
            self.assertTrue(names)
            self.assertTrue(set(names).issubset(ids), names)
            self.assertTrue(columns[2], "Missing acceptance evidence")

    def test_agent_skill_and_brief_link_resolve(self):
        for relative in (
            "agents/video_creator_agent_md.md",
            "agents-skills/skills/video-production/SKILL.md",
            "templates/workflows/video-production-brief.md",
        ):
            with self.subTest(relative=relative):
                path = ROOT / relative
                links = re.findall(r"\]\(([^)]+style-catalog\.md)\)",
                                   path.read_text(encoding="utf-8"))
                self.assertEqual(len(links), 1)
                self.assertEqual((path.parent / links[0]).resolve(), REF.resolve())

    def test_catalog_keeps_existing_production_routes(self):
        catalog = REF.read_text(encoding="utf-8")
        for reference in ("lightweight-video-workflow.md", "kinetic-explainer.md"):
            self.assertIn(f"]({reference})", catalog)
            self.assertTrue((REF.parent / reference).is_file())


if __name__ == "__main__":
    unittest.main()
