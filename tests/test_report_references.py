"""HTML e Markdown trazem as referências do achado; o Markdown traz os exemplos inseguro/seguro (#47)."""

from __future__ import annotations

import unittest
from unittest import mock

from codeguard.core.models import Finding, ScanResult, Severity
from codeguard.core.scanner import CodeGuardScanner
from codeguard.report import exporter
from codeguard.report.exporter import export_html, export_markdown


def _scan() -> ScanResult:
    return CodeGuardScanner().scan_snippet("eval(x)\n", language="python", virtual_filename="app.py")


def _result_with(**overrides: object) -> ScanResult:
    fields: dict[str, object] = {
        "rule_id": "CG-005",
        "rule_name": "Execução dinâmica",
        "severity": Severity.CRITICAL,
        "category": "A03:2021 - Injection",
        "cwe": "CWE-95",
        "file_path": "app.py",
        "line": 1,
        "snippet": "eval(x)",
        "description": "d",
        "recommendation": "r",
        "bad_example": "eval(x)",
        "good_example": "ast.literal_eval(x)",
        "references": ["https://cwe.mitre.org/data/definitions/95.html"],
    }
    fields.update(overrides)
    return ScanResult(findings=[Finding(**fields)], scanned_files=["app.py"]).finalize()  # type: ignore[arg-type]


def _html_both_ways(result: ScanResult) -> dict[str, str]:
    with mock.patch.object(exporter, "HAS_JINJA2", False):
        fallback = export_html(result)
    return {"jinja2": export_html(result), "sem jinja2": fallback}


class TestReferencesInReports(unittest.TestCase):
    def setUp(self) -> None:
        self.result = _scan()
        self.finding = self.result.findings[0]
        self.assertTrue(self.finding.references, "a regra CG-005 deveria ter referências")

    def test_html_links_every_reference(self) -> None:
        for name, html in _html_both_ways(self.result).items():
            with self.subTest(html=name):
                self.assertIn("Referências para aprofundamento", html)
                for url in self.finding.references:
                    self.assertIn(f'<a href="{url}" target="_blank" rel="noopener noreferrer">{url}</a>', html)

    def test_markdown_links_every_reference(self) -> None:
        markdown = export_markdown(self.result)
        self.assertIn("**Referências para aprofundamento:**", markdown)
        for url in self.finding.references:
            self.assertIn(f"- <{url}>", markdown)

    def test_markdown_shows_bad_and_good_examples(self) -> None:
        markdown = export_markdown(self.result)
        self.assertIn(f"**Exemplo inseguro:**\n\n```\n{self.finding.bad_example.rstrip()}\n```", markdown)
        self.assertIn(f"**Exemplo seguro:**\n\n```\n{self.finding.good_example.rstrip()}\n```", markdown)

    def test_finding_without_references_or_examples_has_no_empty_sections(self) -> None:
        result = _result_with(references=[], bad_example="", good_example="")
        markdown = export_markdown(result)
        self.assertNotIn("Referências", markdown)
        self.assertNotIn("Exemplo inseguro", markdown)
        for name, html in _html_both_ways(result).items():
            with self.subTest(html=name):
                self.assertNotIn("Referências para aprofundamento", html)


class TestReferencesAreSafe(unittest.TestCase):
    """Regras externas (--rules-dir) podem trazer referências maliciosas."""

    def test_only_http_links_are_clickable(self) -> None:
        result = _result_with(references=["javascript:alert(1)", "https://exemplo.org/a"])
        for name, html in _html_both_ways(result).items():
            with self.subTest(html=name):
                self.assertNotIn('href="javascript:', html)
                self.assertIn("<li>javascript:alert(1)</li>", html)
                self.assertIn('href="https://exemplo.org/a"', html)
        markdown = export_markdown(result)
        self.assertIn("- `javascript:alert(1)`", markdown)
        self.assertIn("- <https://exemplo.org/a>", markdown)

    def test_reference_is_escaped(self) -> None:
        result = _result_with(references=['https://x.org/"><script>alert(1)</script>'])
        for name, html in _html_both_ways(result).items():
            with self.subTest(html=name):
                self.assertNotIn("<script>alert(1)", html)
                self.assertIn("&lt;script&gt;", html)
        self.assertIn('`https://x.org/"><script>alert(1)</script>`', export_markdown(result))

    def test_example_with_backticks_does_not_break_the_code_block(self) -> None:
        result = _result_with(bad_example="x = ```\nfim")
        markdown = export_markdown(result)
        self.assertIn("````\nx = ```\nfim\n````", markdown)


if __name__ == "__main__":
    unittest.main()
