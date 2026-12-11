# Validação de QA — CodeGuard

Registro do que foi validado em cada funcionalidade, requisito e regra, com a evidência e o que ainda falta.

**Versão validada:** `main` no commit `5ddb7ae`, em Linux com Python 3.12 (2026-12-10). Nessa versão, 173 testes passam, o `ruff` não aponta nada e o benchmark do CI acerta 42 de 42.

**Teste manual (2026-12-10):** instalação e uso seguindo só o README, no Windows (PowerShell, Python 3.14, README da `main`) e no Linux (WSL com Ubuntu, Python 3.12, roteiro novo do PR #53). O resultado está em [Teste manual de instalação e uso](#teste-manual-de-instalação-e-uso).

| Situação | Significado |
|---|---|
| ✅ Passou | Atende ao critério de aceite |
| 🟡 Com ressalva | Funciona, mas falha em parte dos casos |
| ❌ Não passou | O critério de aceite não é atendido |
| ⏳ Falta validar | Depende de teste manual ou leitura |

## Resumo

| | ✅ | 🟡 | ❌ | ⏳ |
|---|---|---|---|---|
| Funcionalidades (37) | 31 | 6 | 0 | 0 |
| Requisitos não funcionais (9) | 7 | 1 | 1 | 0 |

## Funcionalidades

| ID | Funcionalidade | Situação | Evidência |
|---|---|---|---|
| RF-01 | Upload de arquivo | ✅ | `test_ui_flow.py`. Arquivo com BOM agora é analisado (#19): `test_scanner_and_sec.py` |
| RF-02 | Colar trecho | ✅ | `test_ui_flow.py`. Trecho Python com recuo agora gera achados (#20): `test_scanner_and_sec.py` |
| RF-03 | Upload de `.zip` | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-04 | Detecção de linguagem | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-05 | Limites de entrada | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-06 | Exemplos prontos | ✅ | `test_ui_flow.py`: todos os exemplos, vulneráveis e corrigidos |
| RF-07 | Regras por padrão de texto | ✅ | `test_corpus_regression.py`, benchmark do CI |
| RF-08 | Regras por estrutura | ✅ | Casos da CG-013 no corpus, benchmark do CI |
| RF-09 | Vários arquivos | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-10 | Localização precisa | ✅ | O benchmark do CI exige a linha exata do gabarito |
| RF-11 | Tratamento de erros | 🟡 | `test_scanner_and_sec.py`. `.zip` corrompido não derruba mais a análise (#29): 1.500 variações testadas, nenhuma quebra; a CLI devolve código 2. Ressalva: `.7z` e outros binários não suportados aparecem como falha da análise, sem indicar o `.zip` (#50, aberta) |
| RF-12 | Cobertura mínima | ✅ | Cada padrão do enunciado tem ao menos uma regra |
| RF-13 | Metadados das regras | ✅ | `test_rules.py`: nenhum campo vazio nas 22 regras |
| RF-14 | Categoria de risco | ✅ | `test_rules.py`, `test_ui_flow.py` |
| RF-15 | Catálogo navegável | ✅ | `test_ui_flow.py`: lista completa e busca. Teste manual: a busca procura pedaços do texto ("CWE-20" também traz a CWE-209) e não olha a descrição |
| RF-16 | Regra nova sem mexer no núcleo | ✅ | `test_loader_new_rule.py`: o exemplo do README funciona |
| RF-17 | Ativar e desativar regras | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-18 | Lista de achados | 🟡 | `test_ui_flow.py`: a lista é igual ao resultado do motor. Ressalva: o resultado anterior continua na tela quando a entrada ou a configuração muda (#43, correção no PR #49, ainda não mergeado) |
| RF-19 | Detalhe do achado | ✅ | `test_ui_flow.py`: linha destacada, descrição e recomendação |
| RF-20 | Severidade | ✅ | `test_ui_flow.py` |
| RF-21 | Filtros e ordenação | ✅ | `test_ui_flow.py`: os quatro filtros combinados e a ordem por gravidade |
| RF-22 | Resumo da análise | ✅ | `test_ui_flow.py`: os números batem com a lista |
| RF-23 | Estado vazio | 🟡 | `test_ui_flow.py`: avisa as limitações e não diz que está tudo certo quando a análise falha. Ressalva: sem nenhum arquivo analisado, a CLI diz "Nenhum padrão inseguro foi detectado" (#55, aberta), e a tela mostra score "Baixo" e os botões de exportar (issue aberta pela QA) |
| RF-24 | Descrição do problema | ✅ | Presente nas 22 regras. Lidas no catálogo durante o teste manual. As "limitações conhecidas" ficam na descrição, por decisão da QA |
| RF-25 | Recomendação de correção | ✅ | `test_rules.py`, `test_ui_flow.py` |
| RF-26 | Exemplo inseguro e seguro | 🟡 | Nas 22 regras, o inseguro dispara e o seguro não. Ressalva: o exemplo não acompanha a linguagem do achado; 15 das 17 regras de Python e JavaScript só têm exemplo em Python (#48, aberta) |
| RF-27 | Referências | ✅ | `test_ui_flow.py` |
| RF-28 | Exportar resultado estruturado | ✅ | JSON com todos os achados e metadados; `test_contract_schemas.py` |
| RF-29 | Relatório legível | 🟡 | HTML com todos os achados, sem depender de arquivos externos, e compreensível aberto fora da ferramenta (teste manual). Ressalvas: não informa a severidade mínima nem as regras desligadas (#45), data e hora diferentes ou ausentes entre os formatos (#46), HTML e Markdown sem as referências (#47); todas abertas |
| RF-30 | Pontuação de risco | ✅ | Igual ao cálculo documentado no README. A tela não explica a conta e o score muda com o filtro (#44, melhoria no PR #51, ainda não mergeado) |
| RF-31 | Linha de comando | ✅ | `test_ui_flow.py`: mesmo resultado da interface. Teste manual no Linux: os 6 comandos do README funcionam |
| RF-32 | Ignorar achado no código | 🟡 | `test_scanner_and_sec.py`. Em React, `{/* codeguard:ignore */}` entre as tags não funciona. Funciona com o comentário dentro da tag: `<div /* codeguard:ignore CG-007 */ ...>` |
| RF-33 | Registro de ignorados | ✅ | `test_ui_flow.py` |
| RF-34 | Severidade mínima | ✅ | `test_ui_flow.py`, `test_scanner_and_sec.py` |
| RF-35 | Excluir pastas e arquivos | ✅ | `test_ui_flow.py`, `test_config_and_ia.py` |
| RF-36 | Explicação assistida | ✅ | `test_ui_flow.py`: desligada por padrão e só explica achados. Testada no modo local, não com a API externa |
| RF-37 | Sugestão de correção assistida | ✅ | `test_ui_flow.py`: mostra o aviso de revisão. Testada no modo local, não com a API externa |

## Requisitos não funcionais

| ID | Requisito | Situação | Evidência |
|---|---|---|---|
| RNF-01 | Simplicidade de uso | ✅ | Escolher o modo, enviar e analisar: 3 passos, sem cadastro |
| RNF-02 | Explicabilidade | ✅ | Todo achado mostra a regra, a descrição e a recomendação |
| RNF-03 | Desempenho | ✅ | Projeto de demonstração (13 arquivos) em 0,1 s. A linha JS de 20 KB da #17 caiu de 34 s para 0,3 s, e está no teste anti-ReDoS de `test_rules.py` |
| RNF-04 | Segurança da ferramenta | 🟡 | Não executa o código analisado e bloqueia Zip Slip. Os relatórios exportados (HTML, JSON, Markdown e SARIF) escondem os segredos (#22): `test_report_redaction.py`, confirmado no teste manual. Ressalva: a saída de texto da CLI, no terminal e com `-o`, mostra o segredo por extenso, e no CI ela fica nos logs (#54, aberta) |
| RNF-05 | Privacidade | ✅ | Não grava o código analisado; avisa antes de usar IA externa. O envio de estatísticas de uso do Streamlit é desligado no PR #53 |
| RNF-06 | Extensibilidade | ✅ | Mesma evidência da RF-16 |
| RNF-07 | Testabilidade | ✅ | As 22 regras têm caso que dispara e caso seguro em cada linguagem |
| RNF-08 | Instalação simples | ❌ | No Windows, seguindo só o README da `main`, a instalação trava na ativação do ambiente virtual (8 falhas no roteiro). O roteiro novo do PR #53 corrige as 8 e funcionou no Linux. Falta repetir no Windows depois do merge |
| RNF-09 | Transparência de limitações | ✅ | Aviso na interface, na linha de comando, no README e nos relatórios HTML, Markdown e JSON |

## Regras

Os casos são os do corpus de testes, e todos passam. As colunas do benchmark cego usam os projetos da rodada 1, detalhada em [benchmark_cego.md](benchmark_cego.md), rodados de novo na versão validada.

| Regra | Casos que disparam | Casos seguros | Cego: detectadas | Cego: alertas indevidos |
|---|---|---|---|---|
| CG-001 | 41 | 35 | 5 de 6 | 0 |
| CG-002 | 30 | 25 | 5 de 6 | 0 |
| CG-003 | 22 | 12 | 3 de 4 | 0 |
| CG-004 | 47 | 32 | 5 de 6 | 0 |
| CG-005 | 6 | 5 | 4 de 4 | 0 |
| CG-006 | 10 | 8 | 5 de 5 | 0 |
| CG-007 | 12 | 10 | 5 de 8 | 0 |
| CG-008 | 25 | 13 | 3 de 3 | 0 |
| CG-009 | 5 | 4 | 3 de 3 | 0 |
| CG-010 | 24 | 10 | 4 de 4 | 0 |
| CG-011 | 33 | 21 | 3 de 4 | 0 |
| CG-012 | 24 | 11 | 4 de 4 | 0 |
| CG-013 | 4 | 8 | 2 de 3 | 2 |
| CG-014 | 6 | 6 | 3 de 3 | 1 |
| CG-015 | 8 | 11 | 2 de 6 | 3 |
| CG-016 | 21 | 13 | 4 de 4 | 0 |
| CG-017 | 27 | 14 | 4 de 4 | 0 |
| CG-018 | 16 | 9 | 3 de 4 | 0 |
| CG-019 | 15 | 12 | 1 de 4 | 0 |
| CG-020 | 6 | 5 | 2 de 2 | 0 |
| CG-021 | 20 | 9 | 3 de 3 | 0 |
| CG-022 | 13 | 7 | 6 de 7 | 0 |

No total, foram detectadas 79 de 97 falhas, com 6 alertas indevidos (precisão de 92,9% e recall de 81,4%). As regras que mais deixaram passar são a CG-015 (2 de 6), a CG-019 (1 de 4) e a CG-007 (5 de 8). A CG-004 foi melhorada depois da rodada 1 e passou de 3 para 5 de 6.

## Critérios de aceite globais

| Critério | Situação |
|---|---|
| Todas as funcionalidades Must implementadas e demonstráveis | ✅ Com as ressalvas das tabelas acima |
| Cada regra ativa tem descrição, recomendação, severidade e categoria | ✅ |
| Cada regra tem teste com caso que dispara e caso que não dispara | ✅ |
| Projeto vulnerável de demonstração gera os achados esperados | ✅ 42 de 42 |
| Versão corrigida do mesmo projeto não gera alertas indevidos | ✅ |
| A ferramenta nunca executa o código analisado | ✅ |
| Limitações declaradas na interface e na documentação | ✅ |

## Teste manual de instalação e uso

Feito em 2026-12-10, seguindo só o README, sem ajuda externa. Cada problema foi registrado antes de qualquer contorno.

### Instalação no Windows

Com o README da `main`, a instalação só seguiu com um contorno fora do roteiro (`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`). As 8 falhas abaixo estão corrigidas no roteiro novo do PR #53, ainda não mergeado.

| # | Falha no README | Correção |
|---|---|---|
| 1 | Não explica como baixar o projeto (`git clone`, `cd`) nem cita o Git nos pré-requisitos | PR #53 |
| 2 | A ativação do `.venv` falha no PowerShell de fábrica, e sem ela o `pip` instala tudo no Python do sistema | PR #53 |
| 3 | Não explica os avisos de PATH que aparecem quando o `.venv` não está ativo | PR #53 |
| 4 | Não diz qual versão do Python baixar (o CI só testa 3.11 e 3.12) | PR #53 |
| 5 | Não diz em que pasta rodar cada comando | PR #53 |
| 6 | O `pip install -r requirements.txt` fica escondido no bloco da ativação, sem explicação | PR #53 |
| 7 | O Streamlit para e pede e-mail na primeira execução | PR #53 (`showEmailPrompt = false`) |
| 8 | Não explica como abrir a ferramenta de novo num terminal novo | PR #53 |

### Interface, relatórios e linha de comando

| Problema | Situação |
|---|---|
| Resultado anterior continua na tela quando a entrada ou a configuração muda | #43, correção no PR #49 |
| Score de Risco confunde e a tela não explica a conta | #44, melhoria no PR #51 |
| Relatórios não informam a severidade mínima nem as regras desligadas | #45, aberta |
| Data e hora diferentes ou ausentes entre os formatos de relatório | #46, aberta |
| HTML e Markdown sem as referências do achado | #47, aberta |
| Exemplos inseguro e seguro não acompanham a linguagem do achado | #48, aberta |
| `.7z` e outros binários aparecem como falha da análise | #50, aberta |
| Saída de texto da CLI mostra o segredo por extenso | #54, aberta |
| CLI: análise sem nenhum arquivo aparece como código limpo | #55, aberta |
| Tela: sem nenhum arquivo analisado, mostra score e botões de exportar | Issue aberta pela QA |
| Botão "Deploy" do Streamlit aparece na interface | PR #53 (`toolbarMode = "viewer"`) |
| README não avisava que `meu_projeto/` é exemplo | PR #53 |

### Linux

Com o roteiro novo do PR #53, a instalação funcionou do `git clone` até a tela, e o Streamlit não pediu e-mail nem mostrou o botão "Deploy". Upload de `.zip`, os 6 comandos da linha de comando e a reabertura num terminal novo também funcionaram.

## O que falta para a validação final

- [x] Corrigir as issues #17, #19, #20, #22 e #29 e validar de novo
- [ ] Decidir o `codeguard:ignore` entre tags do React: corrigir ou registrar como limitação
- [ ] Validar de novo a tela depois da #40 (RF-36 e RF-37 mudam se o campo de IA sair)
- [x] Usar a interface no navegador e abrir o relatório HTML baixado
- [x] Testar a instalação no Windows seguindo só o README (não passou; corrigido no PR #53)
- [x] Ler as descrições das 22 regras (RF-24)
- [ ] Mergear o PR #53 e repetir a instalação no Windows com o roteiro novo (RNF-08)
- [ ] Mergear os PRs #49 e #51 e validar de novo a RF-18 e a RF-30
- [ ] Corrigir as issues #45, #46, #47, #48, #50, #54 e #55
- [ ] Rodar a rodada 2 do benchmark com projetos novos
- [ ] Ensaiar a demonstração
