"""Os relatórios informam o filtro usado e avisam quando ele tirou achados do resultado (#45)."""

from __future__ import annotations

import contextlib
import io
import json
import unittest
from pathlib import Path
from unittest import mock

from streamlit.testing.v1 import AppTest

from codeguard.cli import main as cli_main
from codeguard.core.models import ScanConfig, ScanResult, Severity
from codeguard.core.rule_loader import load_rules
from codeguard.core.scanner import CodeGuardScanner
from codeguard.report import exporter
from codeguard.report.exporter import export_html, export_json, export_markdown, export_sarif

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = ROOT / "tests" / "samples"
FLASK = SAMPLES / "flask_app" / "vulnerable"
APP = ROOT / "codeguard" / "ui" / "app.py"
RULES = load_rules()


def _keys(result: ScanResult) -> list[tuple[str, str, int]]:
    return [(f.rule_id, f.file_path, f.line) for f in result.findings]


def _scan(path: Path = FLASK, **config: object) -> ScanResult:
    return CodeGuardScanner(rules=RULES, config=ScanConfig(**config)).scan_path(path)  # type: ignore[arg-type]


class TestScannerRecordsFilter(unittest.TestCase):
    def setUp(self) -> None:
        self.full = _scan()
        self.assertGreater(len(self.full.findings), 10)

    def test_no_filter(self) -> None:
        self.assertEqual(self.full.min_severity, Severity.LOW)
        self.assertEqual(self.full.disabled_rules, [])
        self.assertEqual(self.full.hidden_findings, 0)
        self.assertFalse(self.full.has_filter())

    def test_min_severity_counts_hidden_findings(self) -> None:
        result = _scan(min_severity=Severity.CRITICAL)
        expected = [k for k, f in zip(_keys(self.full), self.full.findings) if f.severity == Severity.CRITICAL]
        self.assertEqual(_keys(result), expected)
        self.assertEqual(result.hidden_findings, len(self.full.findings) - len(expected))
        self.assertEqual(result.min_severity, Severity.CRITICAL)
        self.assertTrue(result.has_filter())

    def test_disabled_rules_are_listed_and_counted(self) -> None:
        cli_style = _scan(disabled_rule_ids={"CG-001", "CG-016"})
        self.assertEqual(cli_style.disabled_rules, ["CG-001", "CG-016"])
        removed = sum(1 for f in self.full.findings if f.rule_id in {"CG-001", "CG-016"})
        self.assertGreater(removed, 0)
        self.assertEqual(cli_style.hidden_findings, removed)

        # Interface: lista de regras marcadas; as desmarcadas contam como desligadas.
        ui_style = _scan(enabled_rule_ids={r.id for r in RULES} - {"CG-001"})
        self.assertEqual(ui_style.disabled_rules, ["CG-001"])

    def test_filtering_at_the_end_matches_running_only_active_rules(self) -> None:
        """As regras são independentes: filtrar no fim dá os mesmos achados de antes."""
        configs = [
            {"min_severity": sev} for sev in Severity
        ] + [
            {"disabled_rule_ids": {"CG-004", "CG-008"}},
            {"enabled_rule_ids": {"CG-001", "CG-005", "CG-012"}, "min_severity": Severity.HIGH},
        ]
        for sample in sorted(SAMPLES.glob("*/vulnerable")):
            for config in configs:
                with self.subTest(amostra=sample.parent.name, config=config):
                    scanner = CodeGuardScanner(rules=RULES, config=ScanConfig(**config))  # type: ignore[arg-type]
                    only_active = CodeGuardScanner(rules=scanner.active_rules()).scan_path(sample)
                    filtered = scanner.scan_path(sample)
                    self.assertEqual(_keys(filtered), _keys(only_active))
                    self.assertEqual(filtered.risk_score, only_active.risk_score)

    def test_suppressed_findings_follow_the_filter(self) -> None:
        code = 'API_KEY = "sk-1234567890abcdef"  # codeguard:ignore\n'
        unfiltered = CodeGuardScanner(rules=RULES).scan_snippet(code, language="python")
        self.assertIn("CG-001", [ig.rule_id for ig in unfiltered.ignored_findings])
        scanner = CodeGuardScanner(rules=RULES, config=ScanConfig(disabled_rule_ids={"CG-001"}))
        result = scanner.scan_snippet(code, language="python")
        self.assertEqual([ig.rule_id for ig in result.ignored_findings], [])
        self.assertEqual(result.hidden_findings, 0)


class TestReportsShowFilter(unittest.TestCase):
    def setUp(self) -> None:
        self.filtered = _scan(min_severity=Severity.CRITICAL, disabled_rule_ids={"CG-005"})
        self.hidden = self.filtered.hidden_findings
        self.assertGreater(self.hidden, 0)
        self.plain = _scan()

    def _html(self, result: ScanResult) -> dict[str, str]:
        with mock.patch.object(exporter, "HAS_JINJA2", False):
            fallback = export_html(result)
        return {"jinja2": export_html(result), "sem jinja2": fallback}

    def test_html_and_markdown_show_filter_and_warning(self) -> None:
        texts = {**self._html(self.filtered), "markdown": export_markdown(self.filtered)}
        for name, text in texts.items():
            with self.subTest(formato=name):
                self.assertIn("severidade mínima Crítica; regras desligadas: CG-005", text)
                self.assertIn(f"{self.hidden} achado(s) ficaram fora deste relatório", text)

    def test_without_filter_shows_config_but_no_warning(self) -> None:
        texts = {**self._html(self.plain), "markdown": export_markdown(self.plain)}
        for name, text in texts.items():
            with self.subTest(formato=name):
                self.assertIn("severidade mínima Baixa; regras desligadas: nenhuma", text)
                self.assertNotIn("ficaram fora deste relatório", text)

    def test_json_and_sarif_carry_the_filter(self) -> None:
        expected = {
            "min_severity": "critical",
            "min_severity_pt": "Crítica",
            "disabled_rules": ["CG-005"],
            "hidden_findings": self.hidden,
        }
        self.assertEqual(json.loads(export_json(self.filtered))["filters"], expected)
        run = json.loads(export_sarif(self.filtered))["runs"][0]
        self.assertEqual(run["properties"]["filters"], expected)

    def test_cli_exports_and_text_show_the_filter(self) -> None:
        args = ["scan", str(FLASK), "--min-severity", "critical", "--disable-rule", "cg-005"]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli_main(args)
        self.assertIn("Filtro: severidade mínima Crítica; regras desligadas: CG-005.", out.getvalue())
        self.assertIn(f"{self.hidden} achado(s) ficaram fora deste resultado", out.getvalue())

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli_main([*args, "--format", "json"])
        self.assertEqual(json.loads(out.getvalue())["filters"]["hidden_findings"], self.hidden)

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli_main(["scan", str(FLASK)])
        self.assertNotIn("Filtro:", out.getvalue())


class TestUiExportsShowFilter(unittest.TestCase):
    def test_demo_with_min_severity_critical(self) -> None:
        """Cenário da issue: exemplo Flask com severidade mínima Crítica."""
        at = AppTest.from_file(str(APP), default_timeout=60).run()
        at.sidebar.selectbox[0].set_value("critical").run()
        at.button(key="mode_btn_demo").click().run()
        next(b for b in at.button if b.label == "Carregar e Analisar Exemplo").click().run()
        self.assertFalse(at.exception)
        result = at.session_state["last_result"]
        self.assertEqual(len(result.findings), 2)
        self.assertEqual(result.hidden_findings, 8)
        self.assertIn("8 achado(s) ficaram fora deste relatório", export_html(result))


if __name__ == "__main__":
    unittest.main()
