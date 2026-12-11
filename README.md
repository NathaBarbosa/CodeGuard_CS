# CodeGuard — Apoio à Revisão de Código Seguro

> Um revisor de segurança leve, transparente e extensível, onde cada achado pode ser explicado por uma regra legível.

[![CI](https://github.com/NathaBarbosa/CodeGuard_CS/actions/workflows/ci.yml/badge.svg)](https://github.com/NathaBarbosa/CodeGuard_CS/actions/workflows/ci.yml)
[![Docker](https://img.shields.io/badge/Docker-ready-0db7c7)](https://github.com/NathaBarbosa/CodeGuard_CS/pkgs/container/codeguard_cs)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE.txt)

O **CodeGuard** analisa arquivos individuais, trechos colados, diretórios ou pacotes `.zip` em **Python**, **JavaScript/Node.js** e manifestos de dependências (`requirements.txt` / `package.json`), identificando padrões inseguros mapeados para o **OWASP Top 10 (2021)** e **CWE**, com descrição clara do problema, comparação entre código inseguro e seguro e exportação de relatórios.

---

## Instalação e Uso em Menos de 5 Minutos

### Pré-requisitos

- **Python 3.11 ou 3.12** (versões testadas). No Windows, baixe em [python.org](https://www.python.org/downloads/) e, na instalação, marque **"Add python.exe to PATH"**.
- **Git**, para baixar o projeto. No Windows, baixe em [git-scm.com](https://git-scm.com/download/win).

Para conferir, abra um terminal (no Windows, o **PowerShell**) e rode:

**Windows:**

```powershell
python --version
git --version
```

**Linux / macOS:**

```bash
python3 --version
git --version
```

Os dois devem mostrar um número de versão. No Linux e no macOS, o comando do Python é `python3`. Depois de ativar o ambiente virtual (passo 2), `python` também funciona.

### 1. Baixar o projeto

Em qualquer pasta do seu computador (por exemplo, o Desktop):

```
git clone https://github.com/NathaBarbosa/CodeGuard_CS.git
cd CodeGuard_CS
```

O `git clone` cria a pasta `CodeGuard_CS`, e o `cd` entra nela. **Todos os comandos a partir daqui são rodados dentro da pasta `CodeGuard_CS`.**

### 2. Criar e ativar o ambiente virtual

O ambiente virtual (`.venv`) é uma pasta onde ficam as bibliotecas do CodeGuard, separadas do Python do seu computador.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

> Se aparecer **"a execução de scripts foi desabilitada neste sistema"**, rode o comando abaixo uma única vez (ele vale só para o seu usuário) e tente ativar de novo:
>
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> .venv\Scripts\Activate.ps1
> ```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

> No Ubuntu e no Debian, se aparecer **"ensurepip is not available"** ou **"The virtual environment was not successfully created"**, falta o pacote do ambiente virtual. Instale, apague a pasta criada pela metade e tente de novo:
>
> ```bash
> sudo apt install python3-venv
> rm -rf .venv
> python3 -m venv .venv
> source .venv/bin/activate
> ```

**Confira:** a linha do terminal deve começar com `(.venv)`. **Se não começar, pare aqui e não siga para o próximo passo**, porque as bibliotecas seriam instaladas no Python do seu computador, fora do projeto.

### 3. Instalar as dependências

Com o `(.venv)` aparecendo:

```
pip install -r requirements.txt
```

Esse comando instala as bibliotecas de que o CodeGuard precisa (Streamlit, PyYAML, Jinja2 etc.). No fim deve aparecer `Successfully installed ...`.

> Se aparecerem avisos como *"is installed in '...' which is not on PATH"*, o ambiente virtual **não** estava ativo. Volte ao passo 2.

### 4. Abrir a interface web

Ainda na pasta `CodeGuard_CS`, com o `(.venv)` aparecendo:

```
python -m streamlit run codeguard/ui/app.py
```

- O navegador abre sozinho. Se não abrir, acesse o endereço que aparece no terminal (`http://localhost:8501`).
- Para **encerrar**, volte ao terminal e aperte `Ctrl+C`.

Na interface é possível:

1. Fazer upload de arquivos (`.py`, `.js`, `.jsx`, `.ts`, `.tsx`, `requirements.txt`, `package.json`) ou de um projeto `.zip`;
2. Colar diretamente um trecho de código, com detecção automática de linguagem;
3. Carregar exemplos prontos de demonstração (vulnerável vs. corrigido) com 1 clique;
4. Filtrar por severidade, categoria OWASP, arquivo ou regra e exportar em **HTML**, **JSON**, **Markdown** ou **SARIF**.

### 5. Usar via linha de comando (CLI)

Na pasta `CodeGuard_CS`, com o `(.venv)` ativo:

```
# Analisar um arquivo, diretório ou pacote .zip
python -m codeguard.cli scan tests/samples/flask_app/vulnerable

# Exportar relatório HTML autocontido
python -m codeguard.cli scan tests/samples/flask_app/vulnerable --format html -o relatorio.html

# Exportar resultado estruturado em JSON
python -m codeguard.cli scan tests/samples/express_app/vulnerable --format json -o resultado.json

# Filtrar severidade mínima e desabilitar regra específica
python -m codeguard.cli scan meu_projeto/ --min-severity high --disable-rule CG-008

# Listar todas as regras carregadas no catálogo
python -m codeguard.cli rules

# Rodar o benchmark (VP, FP, FN, precisão e recall) sobre os projetos com gabarito
python -m codeguard.cli benchmark
```

Troque `meu_projeto/` pelo caminho da pasta que você quer analisar. Os caminhos em `tests/samples/` são projetos de exemplo que já vêm com o CodeGuard.

### 6. Docker (opcional)

> **Não é necessário para usar a interface nem a linha de comando.** Esta seção é para quem quer rodar o CodeGuard dentro de um container. Exige o Docker instalado, e os comandos abaixo usam a sintaxe do terminal do Linux/macOS.

A imagem Docker empacota apenas o backend/CLI. Ela não expõe portas nem inicia servidor HTTP: o frontend é uma aplicação Python separada e cuida da rede.

Na pasta `CodeGuard_CS` (não precisa do `.venv`):

```
# Construir a imagem
docker build -t codeguard-backend .

# Listar as 22 regras dentro do container
docker run --rm codeguard-backend python -m codeguard rules

# Analisar um diretório montado como somente leitura
docker run --rm -v "$PWD/tests/samples:/scan:ro" codeguard-backend \
  python -m codeguard scan /scan/flask_app/vulnerable
```

Com Docker Compose:

```
SCAN_DIR=./tests/samples docker compose run --rm codeguard \
  python -m codeguard scan /scan
```

O container roda como usuário não-root (`appuser`). As regras YAML e o template Jinja2 são incluídos no pacote instalado via `pyproject.toml` (`package-data`).

### Para abrir de novo depois

Em **todo terminal novo**, entre na pasta e ative o ambiente antes de abrir a interface:

**Windows (PowerShell):**

```powershell
cd caminho\para\CodeGuard_CS
.venv\Scripts\Activate.ps1
python -m streamlit run codeguard/ui/app.py
```

**Linux / macOS:**

```bash
cd caminho/para/CodeGuard_CS
source .venv/bin/activate
python -m streamlit run codeguard/ui/app.py
```

> Se aparecer **`No module named streamlit`**, o ambiente virtual não está ativo: rode a linha de ativação e tente de novo.

### Problemas comuns

| Mensagem | O que fazer |
|---|---|
| `a execução de scripts foi desabilitada neste sistema` | Rode `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` uma vez (passo 2) |
| `python não é reconhecido...` ou abre a Microsoft Store | Reinstale o Python marcando **"Add python.exe to PATH"** |
| `python: command not found` (Linux / macOS) | Use `python3` fora do ambiente virtual |
| `ensurepip is not available` (Ubuntu / Debian) | Rode `sudo apt install python3-venv` e crie o `.venv` de novo (passo 2) |
| `git não é reconhecido...` | Instale o Git (pré-requisitos) e abra um terminal novo |
| `... which is not on PATH` durante o `pip install` | O `(.venv)` não estava ativo: volte ao passo 2 |
| `No module named streamlit` | Ative o `.venv` antes de abrir a interface |

### Para desenvolvedores (opcional)

Quem só vai usar a ferramenta **não precisa** deste comando. Ele instala o lint, os testes de contrato e o benchmark:

```
pip install -e ".[dev]"
```

---

## Arquitetura do Projeto

```
codeguard/
  core/
    models.py           # Contrato de dados: Finding, Rule, Severity, ScanConfig, ScanResult
    rule_loader.py      # Carregamento recursivo e validação estrita das regras YAML
    regex_engine.py     # Motor por expressões regulares + supressão codeguard:ignore
    ast_engine.py       # Motor estrutural por AST para Python (rotas, IDOR, input, exceções, upload)
    scanner.py          # Orquestração, detecção de linguagem, limites e defesas anti-ZipSlip
    source_utils.py     # Utilitários de código-fonte (mascaramento de comentários)
  rules/
    common/*.yaml       # Regras compartilhadas Python + JavaScript
    python/*.yaml       # Regras específicas Python (AST e desserialização)
    javascript/         # Reservada para regras exclusivas JS/Node (vazia por enquanto; ver README da pasta)
    config/*.yaml       # Regras para manifestos de dependências (CG-022)
  report/
    exporter.py         # Exportadores JSON, HTML, Markdown e SARIF
    metrics.py          # Cálculo de precisão, recall e F1 contra ground_truth.json
    redaction.py        # Mascaramento de segredos antes da exportação
    templates/          # Template Jinja2 do relatório HTML
  ui/
    app.py              # Aplicação web em Streamlit
  cli.py                # Interface de linha de comando
tests/
  samples/              # 3 projetos (Flask, Express, Misto) com versão vulnerável, segura e gabarito
  blind_benchmark/      # 12 projetos do benchmark cego, fora do quality gate do CI (ver docs/benchmark_cego.md)
  blind_benchmark_rodada_2/  # Rodada 2 do benchmark cego (ver docs/benchmark_cego.md)
  blind_benchmark_rodada_3/  # Rodada 3 do benchmark cego, 12 projetos (ver docs/benchmark_cego.md)
  test_rules.py         # Testes positivo + negativo para cada regra (CG-001 a CG-022)
  test_scanner_and_sec.py  # Testes de integração, segurança da ferramenta, CLI e relatórios
  test_contract_schemas.py # Contrato dos models contra agents/schemas/*.json
  test_corpus_regression.py # Regressão do corpus de casos por regra (tests/corpus/)
  test_loader_new_rule.py  # Contrato das regras e regra nova por YAML (usa o exemplo CG-023 deste README)
  test_report_redaction.py # Segredos mascarados nos relatórios exportados
  test_ui_flow.py       # Fluxos da interface web (upload, trecho, filtros, catálogo)
  test_ui_helpers.py    # Funções auxiliares da interface
  test_config_and_ia.py # Configuração da análise, helpers da interface e módulo opcional
  test_blind_benchmark.py  # Integridade do benchmark cego: estrutura, gabaritos e cobertura das regras
  corpus/               # Casos de regressão por regra
auditoria/              # Arquivo .patch histórico (correção de nomes repetidos no upload)
docs/
  architecture_and_decisions.md
  benchmark_report.md
  benchmark_cego.md
  demo_script.md
  validacao_qa.md       # Registro da validação de QA (RF e RNF)
agents/                 # Contrato para agentes (models, schemas, padrões, checklist)
AGENTS.md               # Ponto de entrada para agentes
Dockerfile              # Imagem multi-stage do backend (sem portas HTTP)
.github/workflows/      # ci.yml (lint, testes, benchmark, build Docker) e docker.yml (manual e tags v*)
```

---

## Catálogo de Regras (CG-001 a CG-022)

| ID       | Padrão inseguro                                                                | Linguagens | Motor   | OWASP 2021 | CWE      | Severidade |
| -------- | ------------------------------------------------------------------------------ | ---------- | ------- | ---------- | -------- | ---------- |
| `CG-001` | Segredo ou API key hardcoded                                                   | Py, JS     | Híbrido | A02        | CWE-798  | Alta       |
| `CG-002` | Senha em texto puro / comparação direta                                        | Py, JS     | Híbrido | A02        | CWE-256  | Alta       |
| `CG-003` | Hash fraco para senha (MD5 / SHA-1)                                            | Py, JS     | Híbrido | A02        | CWE-328  | Alta       |
| `CG-004` | SQL montado por concatenação / interpolação                                    | Py, JS     | Híbrido | A03        | CWE-89   | Crítica    |
| `CG-005` | `eval` / `exec` / `new Function` dinâmico                                      | Py, JS     | Híbrido | A03        | CWE-95   | Crítica    |
| `CG-006` | Comando de sistema via shell (`os.system`, `shell=True`, `exec`)               | Py, JS     | Híbrido | A03        | CWE-78   | Crítica    |
| `CG-007` | Renderização vulnerável a XSS (`innerHTML`, `\|safe`, `render_template_string`) | Py, JS     | Regex   | A03        | CWE-79   | Alta       |
| `CG-008` | Modo debug ativo diretamente no código                                         | Py, JS     | Híbrido | A05        | CWE-489  | Média      |
| `CG-009` | Desserialização insegura (`pickle.loads`, `yaml.load`)                         | Py         | AST     | A08        | CWE-502  | Alta       |
| `CG-010` | Verificação TLS/SSL desabilitada (`verify=False`, `rejectUnauthorized: false`) | Py, JS     | Híbrido | A02        | CWE-295  | Média      |
| `CG-011` | Aleatoriedade insegura para tokens (`random`, `Math.random`)                   | Py, JS     | Híbrido | A02        | CWE-338  | Média      |
| `CG-012` | CORS aberto (`*`)                                                              | Py, JS     | Híbrido | A05        | CWE-942  | Média      |
| `CG-013` | Rota web sem proteção de autenticação                                          | Py         | AST     | A01        | CWE-306  | Alta       |
| `CG-014` | Acesso a objeto por ID sem checar dono (IDOR provável)                         | Py         | AST     | A01        | CWE-639  | Média      |
| `CG-015` | Uso direto de entrada HTTP sem validação prévia                                | Py, JS     | Híbrido | A03        | CWE-20   | Média      |
| `CG-016` | Cookie sem `Secure` ou `HttpOnly`                                              | Py, JS     | Híbrido | A05        | CWE-614  | Média      |
| `CG-017` | JWT sem verificação de assinatura ou algoritmo `none`                          | Py, JS     | Híbrido | A07        | CWE-347  | Alta       |
| `CG-018` | Exceção interna ou stack trace exposto ao cliente                              | Py, JS     | Híbrido | A05        | CWE-209  | Baixa      |
| `CG-019` | Log de dado sensível (senha, chave, token)                                     | Py, JS     | Híbrido | A09        | CWE-532  | Média      |
| `CG-020` | Upload de arquivo sem validação de extensão/nome seguro                        | Py         | AST     | A04        | CWE-434  | Média      |
| `CG-021` | Proteção CSRF desativada                                                       | Py, JS     | Híbrido | A01        | CWE-352  | Média      |
| `CG-022` | Dependência sem versão fixada ou vulnerável conhecida                          | Config     | Regex   | A06        | CWE-1104 | Baixa      |

---

## Como Adicionar uma Nova Regra em Menos de 1 Minuto

Basta criar um arquivo `.yaml` dentro de `codeguard/rules/`, sem alterar nenhuma linha de código Python:

```yaml
id: CG-023
name: Uso inseguro de protocolo Telnet
languages: [python]
severity: high
category: A02:2021 - Cryptographic Failures
cwe: CWE-319
engine: regex
pattern: '\bimport\s+telnetlib\b'
description: Telnet transmite credenciais e comandos em texto claro na rede.
recommendation: 'Utilize conexões criptografadas via SSH (ex.: biblioteca Paramiko).'
bad_example: 'import telnetlib'
good_example: 'import paramiko'
references:
  - https://cwe.mitre.org/data/definitions/319.html
```

---

## Supressão Auditável de Falsos Positivos (`codeguard:ignore`)

Para suprimir um falso positivo revisado mantendo rastreabilidade no relatório (`ignored_findings`, RF-33):

```python
# 1. Na mesma linha do achado:
API_KEY = "chave_ficticia_ambiente_teste"  # codeguard:ignore CG-001

# 2. Na linha imediatamente acima (quando for somente comentário):
# codeguard:ignore
os.system("echo teste_local")

# 3. Em funções ou rotas com decoradores (Python):
# Pode ir na linha do decorador, na linha imediatamente acima do primeiro decorador ou na linha do def:
@app.route("/health")  # codeguard:ignore CG-013
def health():
    return "ok"
```

---

## Regra de Cálculo do Score de Risco (0 a 100)

Cada achado soma pontos conforme sua severidade:

- **Crítica:** 25 pontos
- **Alta:** 15 pontos
- **Média:** 7 pontos
- **Baixa:** 3 pontos

O somatório é limitado ao teto de 100 e classificado em: **Baixo** (0–24), **Moderado** (25–49), **Alto** (50–74) ou **Crítico** (75–100, ou >= 50 com achado crítico).

**O score considera só os achados exibidos.** O filtro de severidade mínima (na interface, "Mostrar a partir da severidade") é aplicado antes do cálculo: achados abaixo da severidade escolhida não entram na soma. Por isso o mesmo código pode mostrar scores diferentes conforme o filtro. A interface explica a conta no ajuda (?) ao lado do score e avisa quando o filtro está ativo.

Exemplo com o exemplo vulnerável em Flask da interface:

| Mostrar a partir da severidade | Achados considerados | Soma | Score |
|---|---|---|---|
| Crítica | 2 críticas | 50 | 50/100 |
| Média | 2 críticas, 5 altas, 3 médias | 146 | 100/100 (teto) |

O teto de 100 faz projetos com somas diferentes (146 ou 500, por exemplo) aparecerem com o mesmo score.

---

## Executando os Testes Automatizados

```
# Com unittest (biblioteca padrão):
python -m unittest discover -s tests -t . -v

# Ou com pytest:
pytest -v
```

---

## Limitações Declaradas e Segurança da Própria Ferramenta

1. **Nunca executa o código analisado:** toda inspeção usa apenas leitura textual e `ast.parse`, com proteções contra Zip Slip (Path Traversal em `.zip`), limite de tamanho por arquivo (1 MB) e escape HTML completo nos relatórios exportados.
2. **Escopo da análise:** o CodeGuard não faz análise interprocedural de fluxo de dados (taint analysis) nem substitui ferramentas SAST industriais ou revisão humana de arquitetura e regras de negócio.

---

## Integração Contínua e Entrega

O projeto usa GitHub Actions para lint, testes, benchmark e build da imagem Docker.

### Fluxo CI

O workflow `.github/workflows/ci.yml` roda em todo push e pull request para a `main`, em matriz Python **3.11 / 3.12**:

1. **Lint:** `ruff check .` (erros de sintaxe, imports e nomes indefinidos).
2. **Testes:** `pytest -q` (testes unitários, de integração e de contrato).
3. **Benchmark:** `python -m codeguard.cli benchmark --min-precision 1.0 --min-recall 1.0` (quality gate: falha se precisão ou recall caírem, ou se houver alerta nas versões seguras).
4. **Build Docker:** roda em todo push e pull request, depois de lint e testes.
   - Em pull request, a imagem é construída e validada com smoke tests (as regras carregam e os templates estão empacotados), sem login nem push.
   - Em push para a `main`, a imagem é publicada no GitHub Container Registry (GHCR) nas tags `latest` e `<sha do commit>`.

O workflow `.github/workflows/docker.yml` faz build e push manual (`workflow_dispatch`) ou em tags `v*`.

### Proteção da branch `main`

O merge na `main` exige pull request com os checks `lint-test (3.11)`, `lint-test (3.12)` e `build-docker` verdes e a branch atualizada. Assim, uma alteração que quebre os testes ou o build da imagem não entra na `main`.

### Execução local

Para rodar os mesmos comandos do CI antes de abrir um PR:

```
# Lint
ruff check .

# Testes
pytest -q

# Benchmark
python -m codeguard.cli benchmark --min-precision 1.0 --min-recall 1.0

# Build e smoke test da imagem
docker build -t codeguard-backend .
docker run --rm codeguard-backend python -m codeguard rules
```

### Links

- Actions: https://github.com/NathaBarbosa/CodeGuard_CS/actions/workflows/ci.yml
- Imagem: https://github.com/NathaBarbosa/CodeGuard_CS/pkgs/container/codeguard_cs

---

## Critérios de Aceite Globais

- [ ] Todas as funcionalidades Must implementadas e demonstráveis
- [ ] Cada regra ativa tem descrição, recomendação, severidade e categoria
- [ ] Cada regra tem teste com caso que dispara e caso que não dispara
- [ ] Projeto vulnerável de demonstração gera os achados esperados
- [ ] Versão corrigida do mesmo projeto não gera alertas indevidos
- [ ] A ferramenta nunca executa o código analisado
- [ ] Limitações da ferramenta estão declaradas na interface e na documentação

---

## Rastreabilidade com o Enunciado

| Exigência do enunciado                                   | Funcionalidades que atendem                                      |
| -------------------------------------------------------- | ---------------------------------------------------------------- |
| Leitura ou upload de código                              | RF-01, RF-02, RF-03                                              |
| Identificação de padrões inseguros por regras simples    | RF-07, RF-12                                                     |
| Exibição dos achados                                     | RF-18, RF-19, RF-20                                              |
| Descrição do problema                                    | RF-24                                                            |
| Recomendação de correção                                 | RF-25, RF-26                                                     |
| Associar achado a categorias de risco                    | RF-14                                                            |
| Registrar e exibir achados                               | RF-10, RF-18, RF-28                                              |
| Ferramenta simples, explicável, baseada em regras claras | RF-13, RNF-01, RNF-02                                            |
| Mobilizar ao menos duas disciplinas do módulo            | RF-12 e RF-14 (Código Seguro e Web/Móveis), RNF-04 (Secure SDLC) |

---

## Registro de Decisões

| Ponto                          | Decisão                                                                                | Motivo                                                                                                                                    | Data | Quem decidiu |
| ------------------------------ | -------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ---- | ------------ |
| 8.1 Linguagens                 | Python + JavaScript                                                                    | Cobre backend e web, mostra extensibilidade sem duplicar esforço                                                                          |      |              |
| 8.2 Tamanho do catálogo        | 22 regras (CG-001 a CG-022)                                                            | Cobertura integral do OWASP Top 10 mantendo testes positivos/negativos para 100% das regras                                               |      |              |
| 8.3 Regras por texto/estrutura | Híbrido: Regex para padrões gerais + AST para Python estruturais                       | Detecta falhas impossíveis por busca textual simples (rotas sem proteção, IDOR, upload sem sanitização)                                   |      |              |
| 8.4 Interface                  | Interface web como principal + CLI completa                                            | A web facilita uso didático e demonstração visual; a CLI viabiliza automação local, testes e benchmark reprodutível                       |      |              |
| 8.5 Histórico de análises      | Sem persistência de código analisado em banco de dados                                 | Preserva privacidade por padrão e mantém a ferramenta leve e sem necessidade de cadastro                                                  |      |              |
| 8.7 Severidade                 | Fixa por regra (critical, high, medium, low) com pesos transparentes                   | Previsível, auditável e fácil de justificar tecnicamente durante revisões                                                                 |      |              |
| 8.8 Medição de qualidade       | Benchmark automatizado com 3 projetos vulneráveis + gabarito JSON + versões corrigidas | Permite reportar precisão, recall e F1-Score e comprovar zero alertas nas versões corrigidas                                              |      |              |

---

## Autores

Hellen, Yasmin, Thiago, Yago e Nathã.

---

## Licença

Este projeto está licenciado sob a licença MIT. Veja o arquivo `LICENSE.txt` para mais detalhes.