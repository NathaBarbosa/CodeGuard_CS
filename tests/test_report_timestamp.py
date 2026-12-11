"""Todos os relatórios mostram o mesmo horário: o da análise, com o fuso (#46)."""

from __future__ import annotations

import json
import re
import unittest
from datetime import datetime
from unittest import mock

from codeguard.core.models import ScanResult
from codeguard.core.scanner import CodeGuardScanner
from codeguard.report import exporter
from codeguard.report.exporter import (
    export_html,
    export_json,
    export_markdown,
    export_sarif,
    format_analyzed_at,
)

ANALYZED_AT = "2026-12-11T01:30:00-03:00"
HUMAN = "11/12/2026 01:30:00 (UTC-03:00)"
UTC = "2026-12-11T04:30:00Z"
ISO_WITH_ZONE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}[+-]\d{2}:\d{2}$")


def _scan() -> ScanResult:
    return CodeGuardScanner().scan_snippet("eval(x)\n", language="python", virtual_filename="app.py")


class TestAnalyzedAt(unittest.TestCase):
    def test_scan_records_start_time_with_zone(self) -> None:
        before = datetime.now().astimezone().replace(microsecond=0)
        result = _scan()
        after = datetime.now().astimezone()
        self.assertRegex(result.analyzed_at, ISO_WITH_ZONE)
        moment = datetime.fromisoformat(result.analyzed_at)
        self.assertLessEqual(before, moment)
        self.assertLessEqual(moment, after)
        self.assertEqual(result.to_dict()["analyzed_at"], result.analyzed_at)

    def test_every_scan_entry_point_records_it(self) -> None:
        scanner = CodeGuardScanner()
        results = {
            "trecho": scanner.scan_snippet("x = 1\n", language="python"),
            "upload": scanner.scan_uploaded_files([("a.py", b"x = 1\n")]),
            "caminho": scanner.scan_path("caminho/que/nao/existe"),
        }
        for name, result in results.items():
            with self.subTest(entrada=name):
                self.assertRegex(result.analyzed_at, ISO_WITH_ZONE)


class TestReportsShowTheSameTime(unittest.TestCase):
    def setUp(self) -> None:
        self.result = _scan()
        self.result.analyzed_at = ANALYZED_AT

    def test_human_readable_formats_show_time_and_zone(self) -> None:
        self.assertIn(f"Análise feita em {HUMAN}", export_html(self.result))
        self.assertIn(f"Análise feita em:** {HUMAN}", export_markdown(self.result))

    def test_html_without_jinja2_shows_the_same_time(self) -> None:
        with mock.patch.object(exporter, "HAS_JINJA2", False):
            html = export_html(self.result)
        self.assertIn(f"Análise feita em {HUMAN}", html)

    def test_json_keeps_analysis_time(self) -> None:
        payload = json.loads(export_json(self.result))
        self.assertEqual(payload["analyzed_at"], ANALYZED_AT)
        self.assertNotIn("generated_at", payload)

    def test_sarif_has_the_same_instant_in_utc(self) -> None:
        run = json.loads(export_sarif(self.result))["runs"][0]
        self.assertEqual(run["invocations"][0]["startTimeUtc"], UTC)
        self.assertTrue(run["invocations"][0]["executionSuccessful"])

    def test_exporting_later_does_not_change_the_time(self) -> None:
        first = [export_html(self.result), export_json(self.result), export_markdown(self.result)]
        later = datetime(2030, 1, 1, 12, 0, 0).astimezone()
        with mock.patch.object(exporter, "datetime", wraps=datetime) as fake:
            fake.now.return_value = later
            second = [export_html(self.result), export_json(self.result), export_markdown(self.result)]
        self.assertEqual(first, second)
        self.assertNotIn("2030", "".join(second))


class TestFormatAnalyzedAt(unittest.TestCase):
    def test_formats(self) -> None:
        cases = {
            "2026-12-11T01:30:00-03:00": "11/12/2026 01:30:00 (UTC-03:00)",
            "2026-12-11T04:30:00+00:00": "11/12/2026 04:30:00 (UTC)",
            "2026-12-11T10:00:00+05:30": "11/12/2026 10:00:00 (UTC+05:30)",
            "2026-12-11T04:30:00": "11/12/2026 04:30:00",
            "texto qualquer": "texto qualquer",
        }
        for raw, expected in cases.items():
            with self.subTest(valor=raw):
                self.assertEqual(format_analyzed_at(raw), expected)

    def test_sarif_failed_run_is_not_successful(self) -> None:
        result = CodeGuardScanner().scan_path("caminho/que/nao/existe")
        invocation = json.loads(export_sarif(result))["runs"][0]["invocations"][0]
        self.assertFalse(invocation["executionSuccessful"])
        self.assertTrue(invocation["startTimeUtc"].endswith("Z"))


if __name__ == "__main__":
    unittest.main()
