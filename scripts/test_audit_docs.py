#!/usr/bin/env python3
"""Regression tests for master specification structure and routing."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from audit_docs import EXPECTED_SEVEN_SECTIONS, run_audit, validate_seven_section_headings


def build_valid_doc(extra_body: str = '') -> str:
    sections = ['# Sample Agent: Scope\n']
    for heading in EXPECTED_SEVEN_SECTIONS:
        sections.append(f'{heading}\n\nBody text.\n')
    if extra_body:
        sections.insert(4, extra_body)
    return '\n'.join(sections)


class TestSevenSectionValidator(unittest.TestCase):
    def test_valid_document_passes(self):
        self.assertEqual(validate_seven_section_headings(build_valid_doc()), [])

    def test_rejects_missing_heading(self):
        doc = build_valid_doc().replace('## 5. Definition of done\n', '')
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('missing required H2 heading: ## 5. Definition of done' in e for e in errs))

    def test_rejects_duplicate_heading(self):
        doc = build_valid_doc() + '\n## 3. Inputs and outputs\n\nDuplicate.\n'
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('duplicate required H2 heading (2x): ## 3. Inputs and outputs' in e for e in errs))

    def test_rejects_reordered_headings(self):
        reordered = list(EXPECTED_SEVEN_SECTIONS)
        reordered[2], reordered[3] = reordered[3], reordered[2]
        doc = '# Sample\n\n' + '\n\n'.join(f'{h}\n\nText.' for h in reordered)
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('out of order' in e for e in errs))

    def test_rejects_extra_heading(self):
        doc = build_valid_doc() + '\n## Extra Unnumbered Section\n\nOops.\n'
        errs = validate_seven_section_headings(doc)
        self.assertTrue(any('unexpected extra H2 heading: ## Extra Unnumbered Section' in e for e in errs))

    def test_ignores_headings_inside_backtick_fences(self):
        fenced = '```markdown\n## Fake Heading\n## 1. Mandatory directives\n```\n'
        self.assertEqual(validate_seven_section_headings(build_valid_doc(fenced)), [])

    def test_ignores_headings_inside_tilde_fences(self):
        fenced = '~~~markdown\n## Another Fake Heading\n## 7. Post-task review\n~~~\n'
        self.assertEqual(validate_seven_section_headings(build_valid_doc(fenced)), [])


class TestRoleTables(unittest.TestCase):
    target = 'agents/sample_agent_md.md'
    link = f'[sample]({target})'
    row = f'| Sample | {link} | Reference |\n'
    headings = {
        'AGENTS.md': '## 1. Domain-to-Agent Auto-Routing Matrix',
        'PROJECT_INDEX.md': '## Master specifications',
    }
    headers = {
        'AGENTS.md': '| Task Domain / Trigger | Primary Master Specification(s) | Progressive-Disclosure References |',
        'PROJECT_INDEX.md': '| Area | Specification | Primary references |',
    }

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'agents').mkdir()
        (self.root / self.target).write_text(
            build_valid_doc('**Owns:** scope. **Collaborates on:** work. **Escalates:** conflicts.'),
        )
        override = patch('audit_docs.ROOT', self.root)
        override.start()
        self.addCleanup(override.stop)
        for name in self.headings:
            self.write_table(name, self.row)

    def write_table(self, name, rows):
        (self.root / name).write_text(
            f'{self.headings[name]}\n\n{self.headers[name]}\n'
            f'| --- | --- | --- |\n{rows}\n## Other links\n\nSee {self.link}.\n',
        )

    def test_accepts_one_entry_per_table(self):
        self.assertEqual(run_audit(), [])

    def test_requires_entries_in_the_specification_column(self):
        for name in self.headings:
            with self.subTest(document=name):
                self.write_table(name, f'| {self.link} | No role | {self.link} |\n')
                self.assertEqual(run_audit(), [f'{name}: missing role table entry: {self.target}'])
                self.write_table(name, self.row)

    def test_rejects_duplicate_entries(self):
        for name in self.headings:
            with self.subTest(document=name):
                self.write_table(name, self.row * 2)
                self.assertEqual(run_audit(), [f'{name}: duplicate role table entry (2x): {self.target}'])
                self.write_table(name, self.row)

    def test_ignores_entries_in_fenced_examples(self):
        self.write_table('AGENTS.md', f'```markdown\n{self.row}```\n')
        self.assertEqual(run_audit(), [f'AGENTS.md: missing role table entry: {self.target}'])

    def test_ignores_a_detached_row_in_the_routing_section(self):
        self.write_table('AGENTS.md', f'\nExample below the table.\n\n{self.row}')
        self.assertEqual(run_audit(), [f'AGENTS.md: missing role table entry: {self.target}'])

    def test_unrelated_tables_cannot_supply_or_duplicate_role_entries(self):
        unrelated = f'\n| Example case | Example Markdown | Note |\n| --- | --- | --- |\n{self.row}'
        for name in self.headings:
            with self.subTest(document=name):
                self.write_table(name, unrelated)
                self.assertEqual(run_audit(), [f'{name}: missing role table entry: {self.target}'])
                self.write_table(name, self.row + unrelated)
                self.assertEqual(run_audit(), [])

    def test_fence_terminates_the_designated_table(self):
        for name in self.headings:
            with self.subTest(document=name):
                self.write_table(name, f'~~~markdown\nexample\n~~~\n{self.row}')
                self.assertEqual(run_audit(), [f'{name}: missing role table entry: {self.target}'])
                self.write_table(name, self.row)

    def test_inline_code_cannot_supply_role_entry(self):
        for name in self.headings:
            with self.subTest(document=name):
                self.write_table(name, f'| Sample | ``[`sample`]({self.target})`` | Reference |\n')
                self.assertEqual(run_audit(), [f'{name}: missing role table entry: {self.target}'])
                self.write_table(name, self.row)

    def test_escaped_pipe_stays_inside_its_cell(self):
        for name in self.headings:
            self.write_table(name, f'| Sample \\| Example | [`sample`]({self.target}) | Reference |\n')
        self.assertEqual(run_audit(), [])


if __name__ == '__main__':
    unittest.main()
