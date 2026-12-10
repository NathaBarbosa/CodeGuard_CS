"""Testes do mascaramento de segredos nos relatórios exportados."""

from __future__ import annotations

import json
import unittest

from codeguard.core.scanner import CodeGuardScanner
from codeguard.report.exporter import (
    export_html,
    export_json,
    export_markdown,
    export_sarif,
    mask_secrets,
)

SECRET = "sk-9f8e7d6c5b4a3210XYZ"


def _scan(code: str):
    return CodeGuardScanner().scan_snippet(code, language="python", virtual_filename="trecho.py")


class MaskSecretsTests(unittest.TestCase):
    def test_masks_assignment_keeping_prefix(self) -> None:
        self.assertEqual(mask_secrets(f'API_KEY = "{SECRET}"'), 'API_KEY = "sk-9****"')

    def test_short_password_is_fully_masked(self) -> None:
        self.assertEqual(mask_secrets('password = "senha123"'), 'password = "****"')

    def test_masks_known_token_outside_assignment(self) -> None:
        self.assertNotIn(SECRET, mask_secrets(f"print('{SECRET}')"))

    def test_leaves_normal_code_untouched(self) -> None:
        line = 'API_KEY = os.environ["API_KEY"]'
        self.assertEqual(mask_secrets(line), line)

    def test_is_idempotent(self) -> None:
        once = mask_secrets(f'API_KEY = "{SECRET}"')
        self.assertEqual(mask_secrets(once), once)


class ExportMaskingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = _scan(f'API_KEY = "{SECRET}"\n')

    def test_scan_finds_the_secret(self) -> None:
        self.assertTrue(any(f.rule_id == "CG-001" for f in self.result.findings))

    def test_exports_do_not_contain_full_secret(self) -> None:
        exports = {
            "json": export_json(self.result),
            "html": export_html(self.result),
            "markdown": export_markdown(self.result),
            "sarif": export_sarif(self.result),
        }
        for name, content in exports.items():
            with self.subTest(formato=name):
                self.assertNotIn(SECRET, content)

    def test_json_keeps_file_and_line(self) -> None:
        data = json.loads(export_json(self.result))
        finding = next(f for f in data["findings"] if f["rule_id"] == "CG-001")
        self.assertEqual((finding["file_path"], finding["line"]), ("trecho.py", 1))
        self.assertIn("sk-9****", finding["snippet"])

    def test_context_lines_of_other_findings_are_masked(self) -> None:
        result = _scan(f'API_KEY = "{SECRET}"\neval(user_input)\n')
        self.assertTrue(any(f.rule_id == "CG-005" for f in result.findings))
        self.assertNotIn(SECRET, export_json(result))
        self.assertNotIn(SECRET, export_html(result))

    def test_ignored_findings_are_masked(self) -> None:
        result = _scan(f'API_KEY = "{SECRET}"  # codeguard:ignore\n')
        self.assertTrue(result.ignored_findings)
        self.assertNotIn(SECRET, export_json(result))
        self.assertNotIn(SECRET, export_html(result))

    def test_export_does_not_change_the_scan_result(self) -> None:
        export_json(self.result)
        export_html(self.result)
        finding = next(f for f in self.result.findings if f.rule_id == "CG-001")
        self.assertIn(SECRET, finding.snippet)


if __name__ == "__main__":
    unittest.main()