# Benchmark Cego — CodeGuard

O benchmark do CI (`tests/samples/`) mede se a ferramenta continua acertando casos que ela já conhece, e por isso dá 100%. Este aqui mede o contrário: como ela se sai em código que não foi usado para ajustar as regras.

São 12 mini-projetos em `tests/blind_benchmark/`, cada um com versão vulnerável, versão corrigida e gabarito. Juntos têm 97 vulnerabilidades e cobrem as 22 regras.

## Como rodar

```bash
python -m codeguard.cli benchmark --samples-dir tests/blind_benchmark --min-precision 0 --min-recall 0
```

O comando termina com código 1 enquanto houver alerta nas versões corrigidas. Isso é esperado, e este benchmark não faz parte do CI.

## Regras do jogo

1. O gabarito é escrito antes de rodar a ferramenta.
2. Se a ferramenta errar, corrige-se a regra, nunca o gabarito. Só se mexe no gabarito se ele estiver comprovadamente errado, com registro neste documento.
3. Ao corrigir uma regra, o objetivo é cobrir o padrão geral, não só a linha que falhou aqui.
4. Depois que as regras forem ajustadas com base nestes projetos, eles deixam de ser cegos. Para medir de novo com honestidade, é preciso criar projetos novos.

## Rodada 1 (2026-12-09, commit `c146772`)

| Métrica | Benchmark do CI | Benchmark cego |
|---|---|---|
| Vulnerabilidades no gabarito | 42 | 97 |
| Verdadeiros positivos (VP) | 42 | 77 |
| Falsos positivos (FP) | 0 | 6 |
| Falsos negativos (FN) | 0 | 20 |
| Precisão | 100% | 92,8% |
| Recall | 100% | 79,4% |
| F1 | 100% | 85,6% |
| Alertas nas versões corrigidas | 0 | 6 |

### Por projeto

| Projeto | VP | FP | FN | Alertas na versão corrigida |
|---|---|---|---|---|
| 01_loja_flask | 4 | 1 | 2 | 1 |
| 02_tarefas_fastapi | 7 | 0 | 1 | 0 |
| 03_blog_django | 7 | 0 | 2 | 0 |
| 04_bot_suporte | 6 | 0 | 1 | 0 |
| 05_portal_escolar | 4 | 5 | 3 | 5 |
| 06_etl_vendas | 8 | 0 | 1 | 0 |
| 07_clinica_express | 5 | 0 | 4 | 0 |
| 08_painel_react | 6 | 0 | 0 | 0 |
| 09_chat_node | 6 | 0 | 2 | 0 |
| 10_backup_node | 8 | 0 | 0 | 0 |
| 11_financeiro_ts | 6 | 0 | 3 | 0 |
| 12_delivery_misto | 10 | 0 | 1 | 0 |

### O que passou sem ser detectado (20)

| Regra | Onde | O que escapou |
|---|---|---|
| CG-001 | 07 `server.js:37` | Chave fixa passada direto para `jwt.sign` |
| CG-002 | 05 `portal.py:22` | Senha gravada no banco sem hash |
| CG-003 | 03 `settings.py:22` | `MD5PasswordHasher` como único hasher do Django |
| CG-004 | 01 `app.py:33` | Filtro SQL acrescentado com `+=` |
| CG-004 | 07 `server.js:22` | SQL concatenado com aspas simples dentro da string (issue #18) |
| CG-004 | 11 `lancamentos.ts:6` | Template literal com SQL em várias linhas (limitação documentada na regra) |
| CG-007 | 03 `views.py:34` | `mark_safe` do Django |
| CG-007 | 09 `server.js:27` | `res.send` com template literal e dado do usuário |
| CG-007 | 12 `app.py:27` | `render_template_string` com concatenação |
| CG-011 | 05 `portal.py:44` | `codigo_recuperacao` gerado com `random` |
| CG-013 | 02 `api.py:55` | `Depends(get_sessao)` contou como autenticação, mas é só a conexão com o banco |
| CG-015 | 01 `app.py:30` | Entrada só testada com `if categoria:` contou como validada |
| CG-015 | 07 `server.js:21` e `:43`, 11 `lancamentos.ts:5` | Entrada guardada em variável ou usada dentro de `path.join` |
| CG-018 | 11 `app.ts:19` | `erro.stack` enviado ao cliente |
| CG-019 | 04 `bot.py:18` | `BOT_TOKEN` gravado no log |
| CG-019 | 05 `portal.py:46` | `codigo_recuperacao` gravado no log |
| CG-019 | 09 `server.js:21` | `token` no log dentro de template literal |
| CG-022 | 06 `requirements.txt:2` | `psycopg2-binary` sem versão |

### Alertas indevidos (6)

Os mesmos 6 aparecem na versão vulnerável e na corrigida.

| Regra | Onde | Por que é indevido |
|---|---|---|
| CG-013 (2x) | 05, `/cadastro` e `/recuperar-senha` | São rotas públicas por natureza |
| CG-014 | 01, alteração de preço | Produto da loja não tem dono |
| CG-015 (3x) | 05, `Schema().load(request.get_json())` | A entrada está sendo validada por um esquema, como a própria regra recomenda |

Reexecutada em 2026-12-11 (commit `1e772b9`), já com as regras corrigidas a partir dela: 79 VP, 6 FP, 18 FN (precisão 92,9%, recall 81,4%). Por isso a rodada 1 deixou de ser cega (regra 4).

## Rodada 2 (2026-12-11, commit `1e772b9`)

Um projeto novo em `tests/blind_benchmark_rodada_2/hotel_security_benchmark/` (API de reservas de hotel em Flask, só Python), que não foi usado para ajustar as regras. O gabarito veio pronto e foi revisado antes da execução.

```bash
python -m codeguard.cli benchmark --samples-dir tests/blind_benchmark_rodada_2 --min-precision 0 --min-recall 0
```

| Métrica | Valor |
|---|---|
| Vulnerabilidades no gabarito | 12 (12 regras diferentes) |
| Verdadeiros positivos (VP) | 11 |
| Falsos positivos (FP) | 6 |
| Falsos negativos (FN) | 1 |
| Precisão | 64,7% |
| Recall | 91,7% |
| F1 | 75,9% |
| Alertas na versão corrigida | 6 |

### O que passou sem ser detectado (1)

| Regra | Onde | O que escapou |
|---|---|---|
| CG-019 | `app.py:91` | Código de recuperação de senha (`code`) gravado no log; o nome `code` não é reconhecido como dado sensível. É o mesmo tipo de falha da rodada 1 com `codigo_recuperacao` |

### Alertas fora do gabarito

| Regra | Onde | Versão vulnerável | Versão corrigida | Observação |
|---|---|---|---|---|
| CG-013 | `/rooms`, `/partner-rates`, `/recover` | sim | sim | Rotas públicas por natureza, como na rodada 1 |
| CG-013 | `/reservations` | sim | sim | Na corrigida, a rota exige o cookie de sessão e devolve 401 sem ele; a regra não reconhece essa checagem feita à mão |
| CG-015 | `app.py:83` (`url` da query string) | sim | não | Ver "Revisão do gabarito" abaixo |
| CG-015 | `app.py:89` / `:95` (`email` do formulário) | sim | sim | O valor só é repassado para gerar o código |
| CG-014 | `app.py:80` (versão corrigida) | não | sim | A checagem de dono vem logo depois da busca (linha 83), e a regra não a enxerga |

### Revisão do gabarito (feita antes da execução)

Os 12 itens conferem com as linhas e com as regras. Dois pontos ficaram em aberto e o gabarito **não** foi alterado (regra 2):

- `app.py:83`: a URL vem da query string e vai direto para o `requests.get`, sem validação. Poderia ser CG-015 (a ferramenta alertou).
- `requirements.txt`: `requests==2.32.3` tem vulnerabilidade conhecida, corrigida na 2.32.4. Poderia ser CG-022 (a ferramenta não alertou).

### Comparação com a rodada 1

O recall foi maior (91,7% contra 79,4%) e a precisão, menor (64,7% contra 92,8%). Os erros repetem padrões já vistos na rodada 1: CG-013 em rotas públicas e CG-019 com nomes de dado sensível que a regra não conhece. Com um projeto só, os números variam muito com cada acerto ou erro.

## Rodada 3 (2026-12-11, commit `312990a`)

12 projetos novos em `tests/blind_benchmark_rodada_3/`, que não foram usados para ajustar as regras: 6 em Python (Flask, FastAPI, Django), 5 em JavaScript/TypeScript (Express, Node puro, React) e 1 misto. O gabarito veio pronto, cobre as 22 regras (cada uma ao menos 3 vezes) e foi revisado antes da execução.

```bash
python -m codeguard.cli benchmark --samples-dir tests/blind_benchmark_rodada_3 --min-precision 0 --min-recall 0
```

| Métrica | Valor |
|---|---|
| Vulnerabilidades no gabarito | 125 |
| Verdadeiros positivos (VP) | 80 |
| Falsos positivos (FP) | 30 |
| Falsos negativos (FN) | 45 |
| Precisão | 72,7% |
| Recall | 64,0% |
| F1 | 68,1% |
| Alertas nas versões corrigidas | 22 |

### Por projeto

| Projeto | VP | FP | FN | Alertas na versão corrigida |
|---|---|---|---|---|
| 01_loja_flask | 15 | 6 | 3 | 9 |
| 02_clinica_fastapi | 11 | 9 | 3 | 3 |
| 03_escola_django | 5 | 1 | 6 | 0 |
| 04_banco_flask | 10 | 4 | 2 | 4 |
| 05_chat_fastapi | 5 | 6 | 3 | 2 |
| 06_delivery_django | 3 | 0 | 4 | 0 |
| 07_loja_express | 9 | 1 | 4 | 0 |
| 08_clinica_node | 5 | 0 | 4 | 0 |
| 09_escola_react_ts | 2 | 0 | 3 | 1 |
| 10_banco_express | 5 | 0 | 5 | 0 |
| 11_delivery_node | 3 | 0 | 5 | 0 |
| 12_chat_hibrido | 7 | 3 | 3 | 3 |

### O que passou sem ser detectado (45), por regra

| Regra | FN | Padrão que escapou |
|---|---|---|
| CG-022 | 11 | Versões vulneráveis fora da lista da regra (Django 3.2.x, Pillow 8.2.0, PyJWT 2.1.0, Werkzeug 2.0.1, fastapi 0.68/0.70, requests 2.24.0, express 4.16.0, jsonwebtoken 8.5.1, dompurify 2.2.0) |
| CG-002 | 7 | Senhas em texto puro dentro de dicionário/objeto e comparação `USUARIOS[nome] == senha`; `self.password = password` no model |
| CG-015 | 4 | Entrada guardada em variável ou passada direto para outra função; redirect com `window.location.href` |
| CG-007 | 3 | HTML montado com f-string no Django; `res.send` com template literal (como na rodada 1) |
| CG-008 | 3 | `DEBUG_MODE = True` e `debugMode: true` / `debug: true` em objeto de configuração JS |
| CG-019 | 3 | Senha/PIN em log com f-string ou como argumento separado do `console.log` |
| CG-020 | 3 | Nome do arquivo enviado usado no caminho com `os.path.join` ou concatenação; `request.FILES` no Django |
| CG-001 | 2 | Nomes não reconhecidos como segredo (`BANK_GATEWAY_TOKEN`, `swiftKey`) |
| CG-012 | 2 | `["*"]` guardado numa variável de configuração e usado em outro arquivo |
| CG-013 | 2 | Views do Django sem decorador de login |
| CG-021 | 2 | Rota `app.post` do Express sem middleware de CSRF |
| CG-011 | 1 | `Math.floor(Math.random() * N)` |
| CG-014 | 1 | Busca em dicionário por ID numa view do Django |
| CG-016 | 1 | `document.cookie` sem `Secure` no front-end |

### Alertas fora do gabarito (30 na versão vulnerável, 22 na corrigida)

| Regra | Vulnerável | Corrigida | O que acontece |
|---|---|---|---|
| CG-013 | 20 | 12 | Rotas que o gabarito não marca como sem autenticação: autenticação feita à mão (JWT lido do cabeçalho), rotas públicas ou rotas cuja falha o gabarito atribui a outra regra. O gabarito marca só 4 |
| CG-015 | 2 | 4 | Leitura do corpo/parâmetro em linha diferente da do gabarito, ou entrada já validada (`validate_search_term`) |
| CG-014 | 1 | 3 | Na corrigida, a checagem de dono vem logo depois da busca (como na rodada 2) |
| CG-005 | 0 | 1 | `eval` sobre AST com nós restritos e sem builtins |
| CG-007 | 0 | 1 | `dangerouslySetInnerHTML` com HTML já sanitizado pelo DOMPurify |
| CG-016 | 1 | 0 | `CSRF_COOKIE_HTTPONLY = False`, que é o padrão do Django e não é cookie de sessão |
| CG-001, CG-011, CG-020, CG-022 | 6 | 1 | Casos da seção abaixo e alertas na linha vizinha à do gabarito |

### Revisão do gabarito e do material

Revisão feita antes da execução: os 125 itens conferem com as linhas (o `trecho` bate exatamente) e com as regras. Pontos de interpretação, mantidos: CG-015 para `window.location.href` (09), CG-016 para `document.cookie` (09), CG-021 para `app.post` sem middleware (07 e 10), e CG-022 com 18 itens (14% do total, peso grande na nota).

Depois da execução, a conferência dos alertas mostrou falhas do próprio material em que a ferramenta estava certa. O gabarito **não** foi alterado (regra 2):

- `02/security.py:5`: `SECRET_KEY = "clinic-jwt-secret"` fixo na versão vulnerável **e na corrigida**, fora do gabarito.
- `07/config.js:4`: `jwtSecret` fixo na versão vulnerável, fora do gabarito.
- `02/requirements.txt`: `uvicorn` e `python-jose` sem versão, fora do gabarito.
- `05/rooms.py:11`: a sala é devolvida pelo ID sem checar o dono (IDOR); o gabarito marca só CG-013 nessa rota.

Efeito da tolerância de 2 linhas: em arquivos de dependência, um alerta conta como acerto da dependência vizinha. Na linha exata, a ferramenta acertou 5 dos 18 CG-022, e não 7.

### Comparação entre as rodadas

| Métrica | Rodada 1 | Rodada 2 | Rodada 3 |
|---|---|---|---|
| Projetos | 12 | 1 | 12 |
| Vulnerabilidades | 97 | 12 | 125 |
| Precisão | 92,8% | 64,7% | 72,7% |
| Recall | 79,4% | 91,7% | 64,0% |
| F1 | 85,6% | 75,9% | 68,1% |
| Alertas nas versões corrigidas | 6 | 6 | 22 |

A rodada 3 é a mais representativa: é a maior, a mais variada e foi escrita só a partir do catálogo, sem acesso à implementação das regras. Os erros confirmam os padrões das rodadas anteriores (CG-013 sem reconhecer autenticação feita à mão, CG-014 sem ver a checagem de dono depois da busca, CG-019 e CG-001 dependentes do nome da variável) e mostram lacunas novas em CG-002, CG-022 e no código JavaScript.

## Limitações desta medição

- Os projetos foram escritos a partir do catálogo do documento de escopo, e parte das regras já era conhecida. O gabarito foi fechado antes da execução, mas o teste não é 100% cego.
- A rodada 2 tem um único projeto, só em Python, cobrindo 12 das 22 regras. Serve para comparar padrões de erro, não como medida geral.
- Na rodada 3, o gabarito tem omissões confirmadas (seção da rodada 3), que contam como falso positivo para a ferramenta.
- São projetos pequenos e didáticos. Os números não representam o desempenho em sistemas reais.
- O cálculo aceita diferença de até 2 linhas entre o achado e o gabarito.
