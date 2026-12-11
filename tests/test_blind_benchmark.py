"""Integridade do benchmark cego (RNF-07): estrutura, gabaritos e cobertura das regras.

Não verifica a nota da ferramenta de propósito: os erros dela nesses projetos são o que se quer medir.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from codeguard.core.rule_loader import load_rules

BLIND_DIR = Path(__file__).resolve().parent / "blind_benchmark"
ROUND_2_DIR = BLIND_DIR.with_name("blind_benchmark_rodada_2")
ROUND_3_DIR = BLIND_DIR.with_name("blind_benchmark_rodada_3")


class TestBlindBenchmarkIntegrity(unittest.TestCase):
    def setUp(self) -> None:
        self.rule_ids = {rule.id for rule in load_rules()}

    def _check_round(self, root: Path, min_projects: int) -> set[str]:
        """Valida cada projeto da rodada e devolve as regras que o gabarito cobre."""
        projects = sorted(p for p in root.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(projects), min_projects)

        covered: set[str] = set()
        for project in projects:
            with self.subTest(project=project.name):
                self.assertTrue(any((project / "safe").rglob("*.*")), "sem versão corrigida")
                data = json.loads((project / "ground_truth.json").read_text(encoding="utf-8"))
                self.assertTrue(data["expected_findings"])
                for item in data["expected_findings"]:
                    self.assertIn(item["rule_id"], self.rule_ids)
                    source = project / "vulnerable" / item["file"]
                    lines = source.read_text(encoding="utf-8").splitlines()
                    self.assertTrue(1 <= item["line"] <= len(lines), f"linha inexistente: {item}")
                    line = lines[item["line"] - 1]
                    self.assertTrue(line.strip(), f"linha vazia: {item}")
                    if "trecho" in item:
                        self.assertEqual(line.strip(), item["trecho"].strip(), f"trecho não confere: {item}")
                    covered.add(item["rule_id"])
        return covered

    def test_projects_have_valid_ground_truth_covering_all_rules(self) -> None:
        self.assertEqual(self._check_round(BLIND_DIR, min_projects=10), self.rule_ids)

    def test_round_2_has_valid_ground_truth(self) -> None:
        self.assertTrue(self._check_round(ROUND_2_DIR, min_projects=1))

    def test_round_3_has_valid_ground_truth_covering_all_rules(self) -> None:
        self.assertEqual(self._check_round(ROUND_3_DIR, min_projects=10), self.rule_ids)


if __name__ == "__main__":
    unittest.main()
