# Contrato dos Models — CodeGuard

> Fonte da verdade: `codeguard/core/models.py`.
> Qualquer mudanca de campo, tipo, default ou `to_dict()` exige atualizar **este
> arquivo**, `agents/schemas/*.json` e rodar `pytest tests/test_contract_schemas.py`.

## Visao geral

```mermaid
classDiagram
    class Severity {
        +CRITICAL
        +HIGH
        +MEDIUM
        +LOW
        +label_pt
        +rank
        +weight
        +from_str(value)
    }
    class Rule {
        +id
        +name
        +languages
        +severity
        +category
        +cwe
        +engine
        +description
        +recommendation
        +bad_example
        +good_example
        +pattern
        +patterns
        +ast_check
        +phase
        +references
        +enabled
        +source_file
        +all_patterns()
        +applies_to(language)
        +to_dict()
    }
    class Finding {
        +rule_id
        +rule_name
        +severity
        +category
        +cwe
        +file_path
        +line
        +column
        +snippet
        +context_before
        +context_after
        +description
        +recommendation
        +bad_example
        +good_example
        +references
        +engine
        +language
        +ai_explanation
        +ai_fix_suggestion
        +to_dict()
    }
    class IgnoredFinding {
        +rule_id
        +rule_name
        +severity
        +file_path
        +line
        +snippet
        +reason
        +to_dict()
    }
    class ScanError {
        +file_path
        +error_type
        +message
        +to_dict()
    }
    class ScanResult {
        +findings
        +ignored_findings
        +errors
        +scanned_files
        +skipped_files
        +min_severity
        +disabled_rules
        +hidden_findings
        +duration_ms
        +risk_score
        +risk_level
        +analyzed_at
        +finalize()
        +summary_by_severity()
        +summary_by_category()
        +to_dict()
    }

    Rule --> Severity
    Finding --> Severity
    IgnoredFinding --> Severity
    ScanResult o-- Finding
    ScanResult o-- IgnoredFinding
    ScanResult o-- ScanError
```

## Severity

`Severity` e um `str, Enum` com valores serializados em ingles e rotulos em
portugues.

| Membro | `.value` | `.label_pt` | `.rank` | `.weight` |
|---|---|---|---|---|
| `CRITICAL` | `critical` | `Crítica` | 4 | 25 |
| `HIGH` | `high` | `Alta` | 3 | 15 |
| `MEDIUM` | `medium` | `Média` | 2 | 7 |
| `LOW` | `low` | `Baixa` | 1 | 3 |

`Severity.from_str()` aceita, sem diferenciar maiusculas/minusculas e com
espacos nas pontas:

- `critical`, `critica`, `crítica`
- `high`, `alta`
- `medium`, `media`, `média`
- `low`, `baixa`

Valor desconhecido levanta `ValueError`.

## Rule

`Rule` descreve uma regra declarativa carregada de YAML.

| Campo | Tipo | Default | Invariante |
|---|---|---|---|
| `id` | `str` | obrigatorio | `CG-XXX` (tres digitos) e unico no catalogo |
| `name` | `str` | obrigatorio | nao vazio |
| `languages` | `list[str]` | obrigatorio | pelo menos um de `python`, `javascript`, `config` |
| `severity` | `Severity` | obrigatorio | membro do enum |
| `category` | `str` | obrigatorio | referencia OWASP, ex. `A03:2021 - Injection` |
| `cwe` | `str` | obrigatorio | formato `CWE-<numero>` |
| `engine` | `str` | obrigatorio | `regex`, `ast` ou `hybrid` |
| `description` | `str` | obrigatorio | nao vazio |
| `recommendation` | `str` | obrigatorio | nao vazio |
| `bad_example` | `str` | `""` | exemplo inseguro |
| `good_example` | `str` | `""` | exemplo corrigido |
| `pattern` | `str \| None` | `None` | regex principal (quando `engine` usa regex) |
| `patterns` | `list[str]` | `[]` | regex adicionais |
| `ast_check` | `str \| None` | `None` | identificador do check AST |
| `phase` | `str` | `"MVP"` | fase de entrega |
| `references` | `list[str]` | `[]` | URLs de apoio |
| `enabled` | `bool` | `True` | regra ativa no catalogo |
| `source_file` | `str \| None` | `None` | caminho do YAML de origem |

Metodos:

- `all_patterns()`: retorna `pattern` + `patterns` sem duplicatas.
- `applies_to(language)`: comparacao case-insensitive contra `languages`.
- `to_dict()`: `asdict()` + `severity` como string + `severity_pt`.

`Rule.to_dict()` sempre contem **todas** as chaves acima (inclusive defaults) e
e validado por `agents/schemas/rule.schema.json`.

## Finding

| Campo | Tipo | Default | Observacao |
|---|---|---|---|
| `rule_id` | `str` | obrigatorio | `CG-XXX` |
| `rule_name` | `str` | obrigatorio | copiado da regra |
| `severity` | `Severity` | obrigatorio | copiado da regra |
| `category` | `str` | obrigatorio | copiado da regra |
| `cwe` | `str` | obrigatorio | copiado da regra |
| `file_path` | `str` | obrigatorio | caminho exibido ao usuario |
| `line` | `int` | obrigatorio | base 1 |
| `column` | `int` | `1` | base 1 |
| `snippet` | `str` | `""` | linha/trecho que disparou |
| `context_before` | `list[str]` | `[]` | linhas anteriores |
| `context_after` | `list[str]` | `[]` | linhas posteriores |
| `description` | `str` | `""` | copiado da regra |
| `recommendation` | `str` | `""` | copiado da regra |
| `bad_example` | `str` | `""` | copiado da regra |
| `good_example` | `str` | `""` | copiado da regra |
| `references` | `list[str]` | `[]` | copiado da regra |
| `engine` | `str` | `"regex"` | `regex`, `ast` ou `hybrid` |
| `language` | `str` | `""` | linguagem detectada |
| `ai_explanation` | `str \| None` | `None` | preenchido apenas pela IA opcional |
| `ai_fix_suggestion` | `str \| None` | `None` | preenchido apenas pela IA opcional |

`Finding.to_dict()` inclui `severity` serializada e `severity_pt`.

## IgnoredFinding

Representa um achado suprimido por `codeguard:ignore`.

| Campo | Tipo | Default |
|---|---|---|
| `rule_id` | `str` | obrigatorio |
| `rule_name` | `str` | obrigatorio |
| `severity` | `Severity` | obrigatorio |
| `file_path` | `str` | obrigatorio |
| `line` | `int` | obrigatorio |
| `snippet` | `str` | obrigatorio |
| `reason` | `str` | `"codeguard:ignore"` |

## ScanError

Falha parcial registrada sem interromper a analise.

| Campo | Tipo |
|---|---|
| `file_path` | `str` |
| `error_type` | `str` |
| `message` | `str` |

## ScanConfig

Configuracao de execucao. Nao e serializada inteira em `ScanResult.to_dict()`:
o filtro usado (severidade minima e regras desligadas) vai para `filters`.

| Campo | Tipo | Default |
|---|---|---|
| `min_severity` | `Severity` | `Severity.LOW` |
| `enabled_rule_ids` | `set[str] \| None` | `None` (todas) |
| `disabled_rule_ids` | `set[str]` | `set()` |
| `excluded_dirs` | `set[str]` | `.git`, `node_modules`, `venv`, `.venv`, `env`, `__pycache__`, `dist`, `build`, `.pytest_cache`, `.mypy_cache`, `coverage` |
| `excluded_patterns` | `list[str]` | `[]` |
| `max_file_size_bytes` | `int` | `1_048_576` (1 MB) |
| `max_files_count` | `int` | `200` |
| `max_zip_uncompressed_bytes` | `int` | `10_485_760` (10 MB) |

## ScanResult

| Campo | Tipo | Default |
|---|---|---|
| `findings` | `list[Finding]` | `[]` |
| `ignored_findings` | `list[IgnoredFinding]` | `[]` |
| `errors` | `list[ScanError]` | `[]` |
| `scanned_files` | `list[str]` | `[]` |
| `skipped_files` | `list[dict[str, str]]` | `[]` (chaves `file` e `reason`) |
| `min_severity` | `Severity` | `Severity.LOW` (severidade minima usada na analise) |
| `disabled_rules` | `list[str]` | `[]` (regras do catalogo desligadas pelo usuario, em ordem) |
| `hidden_findings` | `int` | `0` (achados que o filtro tirou do resultado) |
| `duration_ms` | `float` | `0.0` |
| `risk_score` | `int` | `0` |
| `risk_level` | `str` | `"Baixo (Nenhum padrão detectado)"` |
| `analyzed_at` | `str` | inicio da analise (criacao do objeto), ISO 8601 com o fuso da maquina, ex. `2026-12-11T01:30:00-03:00` |

Os relatorios (HTML, JSON, Markdown e SARIF) mostram `analyzed_at`, e nao a hora
da exportacao: assim todos marcam o mesmo instante, mesmo exportados depois.

Metodos:

- `finalize()`: ordena `findings` por severidade (rank desc), caminho (case
  insensitive), linha e `rule_id`; recalcula `risk_score`/`risk_level`.
- `has_filter()`: `True` se a severidade minima nao e `LOW` ou ha regras
  desligadas.
- `summary_by_severity()`: contagem fixa com as quatro chaves.
- `summary_by_category()`: contagem por categoria, ordenada por total desc e
  nome asc.

### Score de risco

`calculate_risk_score()` soma `Severity.weight` de todos os findings, limita a
`[0, 100]` e classifica:

| Faixa | Nivel |
|---|---|
| nenhum arquivo analisado (`finalize()` sem `scanned_files` nem findings) | `Sem resultado: nenhum arquivo analisado` |
| sem findings | `Baixo (Nenhum padrão detectado)` |
| 1–24 | `Baixo` |
| 25–49 | `Moderado` |
| 50–74 | `Alto` |
| 75–100 | `Crítico` |

Falhas criticas tambem elevam para `Crítico` quando o score ja e `>= 50`.

### `ScanResult.to_dict()`

Estrutura **estavel** (validada por `agents/schemas/scan-result.schema.json`):

```json
{
  "analyzed_at": "2026-12-11T01:30:00-03:00",
  "summary": {
    "total_findings": 1,
    "total_ignored": 0,
    "total_errors": 0,
    "scanned_files_count": 1,
    "skipped_files_count": 0,
    "duration_ms": 12.34,
    "risk_score": 25,
    "risk_level": "Moderado",
    "by_severity": {"critical": 1, "high": 0, "medium": 0, "low": 0},
    "by_category": {"A03:2021 - Injection": 1}
  },
  "scanned_files": ["app.py"],
  "skipped_files": [],
  "findings": [],
  "ignored_findings": [],
  "errors": [],
  "filters": {
    "min_severity": "low",
    "min_severity_pt": "Baixa",
    "disabled_rules": [],
    "hidden_findings": 0
  },
  "limitations_notice": "..."
}
```

O scanner roda todas as regras ligadas no catalogo e so no fim aplica o filtro
do usuario (`ScanConfig.min_severity`, `enabled_rule_ids`, `disabled_rule_ids`),
contando em `hidden_findings` os achados que ficaram de fora. Os relatorios
mostram esse filtro e avisam quando `hidden_findings > 0`.

`risk_score` e `risk_level` ficam **dentro de `summary`**, nao no topo.
