"""Smoke-test supervisor entry routing and retained component notices."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MENTOR = ROOT / 'skills' / 'supervisor-research-mentor'


class SupervisorIntegrationTest(unittest.TestCase):
    def test_routes_resolve_and_do_not_register_nested_skills(self):
        entry = (MENTOR / 'SKILL.md').read_text(encoding='utf-8')
        targets = set(re.findall(r'`(vendor/[^`<>]+/WORKFLOW\.md)`', entry))
        self.assertEqual(len(targets), 12)
        for target in targets:
            self.assertTrue((MENTOR / target).is_file(), target)
        self.assertFalse(list((MENTOR / 'vendor').rglob('SKILL.md')))

    def test_license_and_review_boundaries(self):
        entry = (MENTOR / 'SKILL.md').read_text(encoding='utf-8')
        source = (MENTOR / 'SOURCE.md').read_text(encoding='utf-8')
        self.assertIn('anonymous-review.md', entry)
        self.assertIn('CC BY-NC-SA 4.0', source)
        self.assertTrue((MENTOR / 'vendor/LICENSE.supervisor').is_file())
        self.assertTrue((MENTOR / 'vendor/drawio-reconstruction/LICENSE').is_file())


if __name__ == '__main__':
    unittest.main()
