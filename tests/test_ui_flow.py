"""Testes ponta a ponta da interface web: envio de código, resultado, filtros, catálogo e configurações."""

from __future__ import annotations

import io
import unittest
import zipfile
from pathlib import Path

from streamlit.testing.v1 import AppTest

from codeguard.core.rule_loader import load_rules
from codeguard.core.scanner import CodeGuardScanner
from codeguard.ui.app import AI_ASSISTANCE_AVAILABLE

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "codeguard" / "ui" / "app.py"
VULNERABLE = ROOT / "tests" / "samples" / "flask_app" / "vulnerable" / "app.py"
SAFE = ROOT / "tests" / "samples" / "flask_app" / "safe" / "app.py"


def _zip(files: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return buffer.getvalue()


class TestUiFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.at = AppTest.from_file(str(APP), default_timeout=60).run()
        self.assertFalse(self.at.exception)

    def _click(self, label: str) -> None:
        next(b for b in self.at.button if b.label == label).click().run()
        self.assertFalse(self.at.exception)

    def _upload(self, *files: tuple[str, bytes]) -> None:
        self.at.file_uploader[0].set_value([(n, c, "application/octet-stream") for n, c in files]).run()
        self._click("Analisar Arquivos")

    def _paste(self, code: str, language: str = "auto") -> None:
        self.at.button(key="mode_btn_paste").click().run()
        next(s for s in self.at.selectbox if s.label.startswith("Linguagem")).set_value(language).run()
        self.at.text_area[0].set_value(code).run()
        self._click("Analisar Trecho")

    def _metric(self, label: str) -> str:
        return next(m.value for m in self.at.metric if m.label == label)

    def _rows(self) -> list[tuple[str, str, int]]:
        table = self.at.dataframe[0].value
        return [
            (rule.split(" ")[0], file, int(line))
            for rule, file, line in zip(table["Regra"], table["Arquivo"], table["Linha"])
        ]

    def _markdown(self) -> str:
        return "\n".join(m.value for m in self.at.markdown)

    def test_upload_matches_cli_engine_and_summary(self) -> None:
        """RF-01, RF-18, RF-22, RF-31: a lista e o resumo batem com a análise feita fora da interface."""
        self._upload(("app.py", VULNERABLE.read_bytes()))
        expected = CodeGuardScanner().scan_path(VULNERABLE)
        self.assertTrue(expected.findings)
        self.assertEqual(
            sorted((rule, line) for rule, _, line in self._rows()),
            sorted((f.rule_id, f.line) for f in expected.findings),
        )
        self.assertEqual(self._metric("Total de Achados"), str(len(expected.findings)))
        by_severity = [
            int(n) for label in ("Crítica / Alta", "Média / Baixa") for n in self._metric(label).split(" / ")
        ]
        self.assertEqual(sum(by_severity), len(expected.findings))
        self.assertEqual(self._metric("Score de Risco"), f"{expected.risk_score}/100")

    def test_upload_zip_reports_path_and_skips_excluded_folder(self) -> None:
        """RF-03, RF-09, RF-35."""
        self._upload(("p.zip", _zip({"src/a.py": "x = 1\neval(x)\n", "node_modules/b.js": "eval(x);\n"})))
        self.assertEqual([(rule, line) for rule, _, line in self._rows()], [("CG-005", 2)])
        self.assertTrue(self._rows()[0][1].endswith("src/a.py"))

    def test_unsupported_file_is_reported_and_not_called_safe(self) -> None:
        """RF-01, RF-04: arquivo não suportado gera aviso, sem a mensagem de nenhum problema."""
        self._upload(("notas.txt", b"eval(x)"))
        warnings = "\n".join(w.value for w in self.at.warning)
        self.assertIn("notas.txt", warnings)
        self.assertIn("Nenhum arquivo suportado", warnings)
        self.assertEqual(len(self.at.success), 0)

    def test_oversized_file_is_refused_with_explanation(self) -> None:
        """RF-05."""
        self._upload(("grande.py", b"x = 1\n" * 200_000))
        self.assertTrue(any("grande.py" in w.value for w in self.at.warning))

    def _ignored_warnings(self) -> list[str]:
        return [w.value for w in self.at.warning if "arquivo ignorado" in w.value]

    def test_unsupported_binary_and_archive_are_ignored_not_failed(self) -> None:
        """RF-11 (#50): .7z, .rar e imagem vão para os ignorados, com os formatos aceitos."""
        seven_zip = b"7z\xbc\xaf\x27\x1c\x00\x04" + bytes(range(256))
        png = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + bytes(64)
        self._upload(("vulnerable.7z", seven_zip), ("projeto.rar", b"Rar!\x1a\x07\x00" + bytes(64)), ("foto.png", png))
        ignored = self._ignored_warnings()
        self.assertEqual(len(ignored), 3)
        for name in ("vulnerable.7z", "projeto.rar"):
            self.assertTrue(any(name in w and "Compacte o projeto como .zip" in w for w in ignored), name)
        self.assertTrue(any("foto.png" in w and "São analisados" in w for w in ignored))
        self.assertFalse(any(e.label.startswith("⚠️ Avisos / Falhas") for e in self.at.expander))
        self.assertFalse(any("BinaryFile" in w.value for w in self.at.warning))
        self.assertTrue(any("Nenhum arquivo suportado" in w.value for w in self.at.warning))

    def test_supported_file_with_unsupported_archive_is_not_partial_failure(self) -> None:
        """RF-11, RF-23 (#50): o .py é analisado por inteiro; o .7z só não é suportado."""
        self._upload(("app.py", SAFE.read_bytes()), ("vulnerable.7z", b"7z\xbc\xaf\x27\x1c\x00\x04" + bytes(64)))
        warnings = "\n".join(w.value for w in self.at.warning)
        self.assertNotIn("não foi concluída", warnings)
        self.assertIn("vulnerable.7z", warnings)
        self.assertEqual(len(self.at.success), 1)

    def test_broken_supported_files_are_still_failures(self) -> None:
        """RF-11 (#50): .py binário e .zip corrompido continuam como falha da análise."""
        self._upload(("binario.py", b"\x00\x01\x02eval(x)"), ("ruim.zip", b"isto nao e um zip"))
        failures = "\n".join(w.value for w in self.at.warning)
        self.assertIn("binario.py** (`BinaryFile`)", failures)
        self.assertIn("ruim.zip** (`BadZipFile`)", failures)
        self.assertEqual(self._ignored_warnings(), [])
        self.assertEqual(len(self.at.success), 0)

    def test_paste_detects_language_and_shows_details(self) -> None:
        """RF-02, RF-04, RF-10, RF-14, RF-19, RF-24 a RF-27."""
        self._paste('import os\n\ndef f(host):\n    os.system("ping " + host)\n')
        self.assertEqual(self._rows(), [("CG-006", "trecho.py", 4)])
        rule = next(r for r in load_rules() if r.id == "CG-006")
        text = self._markdown()
        for expected in (rule.category, rule.cwe, rule.description, rule.recommendation, rule.references[0]):
            self.assertIn(expected, text)
        code = [c.value for c in self.at.code]
        self.assertTrue(any('>> 4: os.system("ping " + host)' in block for block in code))
        self.assertIn(rule.bad_example, code)
        self.assertIn(rule.good_example, code)

    def test_empty_paste_asks_for_code(self) -> None:
        """RF-02: entrada vazia gera mensagem clara."""
        self._paste("   ")
        self.assertTrue(any("Cole um trecho" in w.value for w in self.at.warning))
        self.assertEqual(len(self.at.metric), 0)

    def test_safe_code_shows_limitations_notice(self) -> None:
        """RF-23, RNF-09."""
        self._upload(("app.py", SAFE.read_bytes()))
        self.assertEqual(self._metric("Total de Achados"), "0")
        self.assertEqual(len(self.at.success), 1)
        self.assertTrue(any("não garante" in i.value for i in self.at.info))

    def test_failed_analysis_is_not_called_safe(self) -> None:
        """RF-11, RF-23."""
        self._upload(("quebrado.py", b"def f(:\n"))
        self.assertTrue(any("quebrado.py" in w.value for w in self.at.warning))
        self.assertEqual(len(self.at.success), 0)

    def _panel_and_exports_visible(self) -> tuple[bool, bool]:
        return (
            any(m.label == "Score de Risco" for m in self.at.metric),
            bool(self.at.get("download_button")),
        )

    def test_nothing_analyzed_shows_no_score_nor_exports(self) -> None:
        """RF-23 (#55): sem arquivo analisado não há selo de score, totais nem relatório."""
        cases = {
            "só tipo não suportado": [("notas.txt", b"eval(x)")],
            ".zip sem arquivo suportado": [("p.zip", _zip({"leia.txt": "oi", "foto.png": "x"}))],
        }
        for name, files in cases.items():
            with self.subTest(caso=name):
                self.setUp()
                self._upload(*files)
                self.assertEqual(self._panel_and_exports_visible(), (False, False))
                warnings = "\n".join(w.value for w in self.at.warning)
                self.assertIn("Nenhum arquivo suportado foi analisado", warnings)
                self.assertEqual(len(self.at.success), 0)

    def test_nothing_analyzed_because_of_errors_points_to_warnings(self) -> None:
        """RF-11, RF-23 (#55): a falha aparece, sem score nem exportação."""
        self._upload(("binario.py", b"\x00\x01eval(x)"))
        self.assertEqual(self._panel_and_exports_visible(), (False, False))
        warnings = "\n".join(w.value for w in self.at.warning)
        self.assertIn("binario.py", warnings)
        self.assertIn("Nenhum arquivo foi analisado (veja os avisos acima)", warnings)

    def test_partial_failure_with_findings_warns_result_is_incomplete(self) -> None:
        """RF-11 (#55): com falha em parte dos arquivos, o resultado é marcado como incompleto."""
        self._upload(("quebrado.py", b"def f(:\n"), ("ruim.py", b"eval(x)\n"))
        self.assertEqual(self._panel_and_exports_visible(), (True, True))
        self.assertTrue(any(w.value.startswith("Análise incompleta") for w in self.at.warning))

    def test_complete_analysis_has_no_incomplete_warning(self) -> None:
        self._upload(("ruim.py", b"eval(x)\n"))
        self.assertEqual(self._panel_and_exports_visible(), (True, True))
        self.assertFalse(any(w.value.startswith("Análise incompleta") for w in self.at.warning))

    def test_demo_samples_run_with_one_click(self) -> None:
        """RF-06."""
        self.at.button(key="mode_btn_demo").click().run()
        picker = next(s for s in self.at.selectbox if "exemplo pronto" in s.label)
        for name in picker.options:
            next(s for s in self.at.selectbox if "exemplo pronto" in s.label).set_value(name).run()
            self._click("Carregar e Analisar Exemplo")
            total = int(self._metric("Total de Achados"))
            if "Vulnerável" in name:
                self.assertGreater(total, 0, name)
            else:
                self.assertEqual(total, 0, name)

    def test_filters_combine(self) -> None:
        """RF-20, RF-21."""
        self._upload(("app.py", VULNERABLE.read_bytes()), ("b.js", b"eval(x);\n"))
        findings = self.at.session_state["last_result"].findings

        def group(label: str):
            return next(g for g in self.at.button_group if g.proto.label == label)

        group("Severidade").set_value(["critical"]).run()
        critical = {(f.rule_id, f.file_path, f.line) for f in findings if f.severity.value == "critical"}
        self.assertEqual(set(self._rows()), critical)
        group("Arquivo").set_value(["b.js"]).run()
        self.assertEqual(self._rows(), [("CG-005", "b.js", 1)])
        group("Arquivo").set_value(["app.py"]).run()
        in_app = {row for row in critical if row[1] == "app.py"}
        self.assertEqual(set(self._rows()), in_app)
        group("Regra").set_value(["CG-004"]).run()
        self.assertEqual(set(self._rows()), {row for row in in_app if row[0] == "CG-004"})
        category = next(f.category for f in findings if f.rule_id == "CG-001")
        group("Categoria OWASP").set_value([category]).run()
        self.assertEqual(len(self.at.dataframe), 0)

    def test_findings_are_sorted_by_severity(self) -> None:
        """RF-21."""
        self._upload(("app.py", VULNERABLE.read_bytes()))
        order = ["Crítica", "Alta", "Média", "Baixa"]
        shown = [order.index(s.split(" ")[1]) for s in self.at.dataframe[0].value["Severidade"]]
        self.assertGreater(len(set(shown)), 1)
        self.assertEqual(shown, sorted(shown))

    def test_export_buttons_are_available(self) -> None:
        """RF-28, RF-29."""
        self._paste("eval(x)\n", "python")
        labels = [b.label for b in self.at.get("download_button")]
        self.assertEqual(
            labels,
            ["Exportar Relatório HTML", "Exportar Resultado JSON", "Exportar Markdown", "Exportar SARIF"],
        )

    def test_suppressed_finding_is_counted_and_listed(self) -> None:
        """RF-32, RF-33."""
        self._paste("eval(x)  # codeguard:ignore CG-005\n", "python")
        self.assertEqual(self._metric("Total de Achados"), "0")
        self.assertEqual(self._metric("Suprimidos (ignore)"), "1")
        self.assertEqual(list(self.at.dataframe[0].value["Regra"]), ["CG-005"])

    def test_rule_toggle_and_min_severity(self) -> None:
        """RF-17, RF-34."""
        code = "import hashlib\neval(x)\nh = hashlib.md5(senha.encode())\n"
        self._paste(code, "python")
        self.assertEqual({rule for rule, _, _ in self._rows()}, {"CG-003", "CG-005"})
        next(s for s in self.at.selectbox if s.label.startswith("Mostrar a partir da severidade")).set_value("critical").run()        
        self._click("Analisar Trecho")
        self.assertEqual({rule for rule, _, _ in self._rows()}, {"CG-005"})
        self.at.checkbox(key="rule_toggle_CG-005").uncheck().run()
        self._click("Analisar Trecho")
        self.assertEqual(self._metric("Total de Achados"), "0")

    def test_catalog_lists_and_filters_rules(self) -> None:
        """RF-15."""

        def listed() -> list[str]:
            return [e.label for e in self.at.tabs[1].expander]

        self.assertEqual(len(listed()), len(load_rules()))
        next(t for t in self.at.text_input if t.label.startswith("Filtrar regras")).set_value("CWE-89").run()
        self.assertEqual(len(listed()), 1)
        self.assertIn("CG-004", listed()[0])

    @unittest.skipUnless(AI_ASSISTANCE_AVAILABLE, "Apoio por IA desativado temporariamente")
    def test_ai_is_off_by_default_and_warns_before_external_use(self) -> None:
        """RF-36, RF-37, RNF-05."""
        self._paste("eval(x)\n", "python")
        ai_label = "🤖 Gerar Explicação Didática e Sugestão Assistida"
        self.assertNotIn(ai_label, [b.label for b in self.at.button])
        next(c for c in self.at.checkbox if c.label.startswith("Habilitar explicação")).check().run()
        self._click(ai_label)
        self.assertTrue(any("Modo utilizado" in i.value and "Local" in i.value for i in self.at.info))
        self.assertTrue(any("Revise e teste" in c.value for c in self.at.caption))
        next(c for c in self.at.checkbox if c.label.startswith("Usar API externa")).check().run()
        self.assertTrue(any("AVISO DE PRIVACIDADE" in w.value for w in self.at.warning))

    def test_score_caption_explains_active_severity_filter(self) -> None:
        self.at.sidebar.selectbox[0].select_index(3).run()  # "critical"
        self._paste("eval(x)\n", "python")
        captions = " ".join(c.value for c in self.at.caption)
        self.assertIn("ou superior", captions)

    def _results_visible(self) -> bool:
        return any(m.label == "Score de Risco" for m in self.at.metric)

    def test_result_stays_while_nothing_changes(self) -> None:
        self._paste("eval(x)\n", "python")
        self.assertTrue(self._results_visible())
        self.at.run()
        self.assertTrue(self._results_visible())

    def test_result_hidden_when_snippet_changes(self) -> None:
        self._paste("eval(x)\n", "python")
        self.at.text_area[0].set_value("x = 1\n").run()
        self.assertFalse(self._results_visible())

    def test_result_hidden_when_input_mode_changes(self) -> None:
        self._paste("eval(x)\n", "python")
        self.at.button(key="mode_btn_upload").click().run()
        self.assertFalse(self._results_visible())

    def test_result_hidden_when_min_severity_changes(self) -> None:
        self._paste("eval(x)\n", "python")
        self.at.sidebar.selectbox[0].select_index(3).run()  # "critical"
        self.assertFalse(self._results_visible())

    def test_result_hidden_when_a_rule_is_toggled(self) -> None:
        self._paste("eval(x)\n", "python")
        rule = next(c for c in self.at.sidebar.checkbox if c.key.startswith("rule_toggle_"))
        rule.uncheck().run()
        self.assertFalse(self._results_visible())

    def test_result_hidden_when_demo_example_changes(self) -> None:
        self.at.button(key="mode_btn_demo").click().run()
        next(b for b in self.at.button if b.label == "Carregar e Analisar Exemplo").click().run()
        self.assertTrue(self._results_visible())
        example = next(s for s in self.at.selectbox if s.label.startswith("Escolha um exemplo"))
        example.select_index(1).run()
        self.assertFalse(self._results_visible())
    def test_ai_section_is_hidden_while_unavailable(self) -> None:
        if AI_ASSISTANCE_AVAILABLE:
            self.skipTest("Apoio por IA está ativo")
        self._paste("eval(x)\n", "python")
        ai_checkboxes = [c for c in self.at.checkbox if c.label.startswith("Habilitar explicação")]
        self.assertFalse(ai_checkboxes)
        ai_label = "🤖 Gerar Explicação Didática e Sugestão Assistida"
        self.assertNotIn(ai_label, [b.label for b in self.at.button])


if __name__ == "__main__":
    unittest.main()
