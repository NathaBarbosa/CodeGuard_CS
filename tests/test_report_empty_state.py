"""Relatórios HTML e Markdown não apresentam como código limpo uma análise vazia ou incompleta."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from codeguard.core.models import NO_FILES_RISK_LEVEL, ScanError, ScanResult
from codeguard.core.scanner import CodeGuardScanner
from codeguard.report import exporter
from codeguard.report.exporter import export_html, export_json, export_markdown

CLEAN_HTML = "Nenhum padrão inseguro conhecido pelas regras ativas foi encontrado"
CLEAN_MD = "Nenhum padrão inseguro detectado pelas regras ativas"
NOTHING = "Nenhum arquivo foi analisado, então este relatório não tem resultado."
INCOMPLETE = "A análise não foi concluída em todos os arquivos"


def _reports(result: ScanResult) -> dict[str, str]:
    with mock.patch.object(exporter, "HAS_JINJA2", False):
        fallback = export_html(result)
    return {"html": export_html(result), "html sem jinja2": fallback, "markdown": export_markdown(result)}


class TestNothingAnalyzed(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        only_txt = Path(self.tmp.name) / "so_txt"
        only_txt.mkdir()
        (only_txt / "notas.txt").write_text("oi\n", encoding="utf-8")
        scanner = CodeGuardScanner()
        self.cases = {
            "caminho inexistente": scanner.scan_path(Path(self.tmp.name) / "meu_projeto"),
            "só tipo não suportado": scanner.scan_path(only_txt),
            "upload só de .txt": scanner.scan_uploaded_files([("notas.txt", b"eval(x)")]),
        }

    def test_reports_say_nothing_was_analyzed(self) -> None:
        for case, result in self.cases.items():
            for name, text in _reports(result).items():
                with self.subTest(caso=case, formato=name):
                    self.assertIn(NOTHING, text)
                    self.assertNotIn(CLEAN_HTML, text)
                    self.assertNotIn(CLEAN_MD, text)
                    self.assertIn(NO_FILES_RISK_LEVEL, text)
                    self.assertNotIn("Nenhum padrão detectado", text)

    def test_html_shows_no_score(self) -> None:
        result = self.cases["caminho inexistente"]
        for name, text in _reports(result).items():
            if name.startswith("html"):
                with self.subTest(formato=name):
                    self.assertNotIn("0/100", text)
                    self.assertIn('<div class="value">—</div>', text)

    def test_errors_and_skipped_files_are_listed(self) -> None:
        for name, text in _reports(self.cases["caminho inexistente"]).items():
            with self.subTest(formato=name):
                self.assertIn("Falhas na análise", text)
                self.assertIn("FileNotFound", text)
        for name, text in _reports(self.cases["só tipo não suportado"]).items():
            with self.subTest(formato=name):
                self.assertIn("1 arquivo(s) ignorado(s)", text)

    def test_json_carries_the_level(self) -> None:
        data = json.loads(export_json(self.cases["caminho inexistente"]))
        self.assertEqual(data["summary"]["risk_level"], NO_FILES_RISK_LEVEL)
        self.assertEqual(data["summary"]["risk_score"], 0)


class TestIncompleteAndCleanAnalyses(unittest.TestCase):
    def test_partial_failure_without_findings_is_not_called_clean(self) -> None:
        result = CodeGuardScanner().scan_uploaded_files([("ok.py", b"x = 1\n"), ("quebrado.py", b"def f(:\n")])
        self.assertTrue(result.scanned_files)
        self.assertTrue(result.errors)
        for name, text in _reports(result).items():
            with self.subTest(formato=name):
                self.assertIn(INCOMPLETE, text)
                self.assertNotIn(CLEAN_HTML, text)
                self.assertNotIn(CLEAN_MD, text)
                self.assertIn("quebrado.py", text)
                self.assertIn("SyntaxError", text)

    def test_clean_analysis_keeps_the_clean_message_and_score(self) -> None:
        result = CodeGuardScanner().scan_uploaded_files([("ok.py", b"x = 1\n")])
        reports = _reports(result)
        self.assertIn(CLEAN_HTML, reports["html"])
        self.assertIn(CLEAN_HTML, reports["html sem jinja2"])
        self.assertIn(CLEAN_MD, reports["markdown"])
        for name, text in reports.items():
            with self.subTest(formato=name):
                self.assertIn("0/100", text)
                self.assertNotIn(NOTHING, text)
                self.assertNotIn("Falhas na análise", text)

    def test_error_messages_are_escaped_in_html(self) -> None:
        result = ScanResult(
            errors=[ScanError(file_path="<b>x</b>.py", error_type="OSError", message="<script>alert(1)</script>")]
        ).finalize()
        for name, text in _reports(result).items():
            if name.startswith("html"):
                with self.subTest(formato=name):
                    self.assertNotIn("<script>alert(1)", text)
                    self.assertNotIn("<b>x</b>", text)
                    self.assertIn("&lt;script&gt;", text)


if __name__ == "__main__":
    unittest.main()
