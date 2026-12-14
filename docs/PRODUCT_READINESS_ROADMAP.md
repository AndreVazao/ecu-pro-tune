# ECU Pro Tune — Roadmap global de prontidão

**Auditoria mais recente:** 02-12-2026 (UTC)  
**Repositório:** [AndreVazao/ecu-pro-tune](https://github.com/AndreVazao/ecu-pro-tune)  
**Branch principal confirmada:** `main`  
**SHA da main nesta revalidação:** `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`  
**Versão declarada:** 0.1.0

Este documento acompanha o produto completo, não apenas uma PR ou branch. Os estados são baseados em código, documentação, API do GitHub e resultados de CI observados. «Implementado» não significa aceitação manual nem validação em ECU.

## Estado global

**Classificação:** protótipo desktop / demonstração simulada; ainda não aceite para release de utilizador final.

| Área | Estado | Evidência / lacuna |
|---|---|---|
| GUI desktop | Implementada | ttkbootstrap/Tk; CI constrói o dashboard; falta aceitação interativa em Windows de utilizador |
| Performance / Showcase | Implementados | Modos presentes na seleção e dashboard |
| Dashboard | Simulação local | RPM e load em séries distintas com escalas explícitas; janela nominal 36 s; sem telemetria real |
| Perfis e mapas | Parcialmente implementados | Config JSON, editor e carregamento local; biblioteca de mapas e associação explícita perfil→mapa aguardam o stack #28/#32/#33/#35; aceitação manual pendente |
| Validação de entrada numérica | Correção em PR #36 | Rejeição de NaN/±Infinity e inteiros fora da representação finita; CI #236/#237 PASS (87 testes), ainda não integrada |
| Backup / rollback | Parcialmente implementados | Operações locais existentes; strict overflow no restauro (#27), gravação atómica de perfis (#30) e publicação atómica de backups (#34) aguardam integração |
| Scheduler | Core + GUI simulada | Listar, criar, actualizar a listagem e cancelar; não existe edição de agendamentos; callbacks apenas simulados, sem escrita ECU |
| Logs | Implementados | Rotação UTF-8; falhas de callback/storage do Scheduler registadas com traceback; callbacks falhados permanecem pendentes para nova tentativa |
| Instalação | CI validado | smoke do instalador em Windows CI; instalação no PC de utilizador por confirmar |
| Build / pacote | CI validado | PyInstaller onedir, metadados Windows, ZIP, manifest e SHA-256 |
| Aceitação manual | PENDENTE | 15 casos; não existe relatório de aceitação real 15/15 PASS no repositório |
| Release publicada | NÃO | API de GitHub Releases devolveu lista vazia nesta auditoria |
| Hardware ECU | FORA DO ÂMBITO ATUAL | Sem driver de escrita, flash ou programação; nenhuma validação física efetuada |

## Arquitetura observada

- **Interface:** `src/app` — seleção de modo, dashboard, navegação para perfis/mapas.
- **Serviços core:** `src/core` — ECUManager (ficheiros de configuração e mapas), ProfileManager, RollbackManager, Scheduler, SoundManager e Logger.
- **Tuning / visualização:** `src/tuning` — editor de mapas numéricos, validators, live graphs e tuning panel.
- **Dados:** `configs/`, `maps/`, perfis guardados, backups, scheduler e logs locais em JSON/ficheiros.
- **Empacotamento:** instalador Windows baseado em Python 3.11, build PyInstaller onedir, ZIP versionado, manifest e checksum.
- **CI:** `.github/workflows/windows-ci.yml` — Windows latest / Python 3.11, dependências, pip check, compileall, pytest, PowerShell acceptance-validator, installer smoke, imports, construção Tk, EXE, startup smoke, pacote e verificação independente.
- **Integrações:** não foi observado backend, API de telemetria, driver de ECU, flashing, escrita de hardware nem ligação a veículo.

## Evidência GitHub desta auditoria

### Revalidação global — 02-12-2026

- Main/default branch confirmada: `main`, SHA `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`; último commit observado em 26-11-2026.
- No início da missão: 36 branches, 11 PRs abertas (#24–#30 e #32–#35), zero issues independentes abertas e zero GitHub Releases.
- Após abertura da PR #36 nesta execução, o inventário passou para 37 branches e 12 PRs abertas; a listagem de branches foi paginada até cursor vazio.
- A main contém um workflow em `.github/workflows/windows-ci.yml`; push CI #200 [45761769528](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45761769528) SUCCESS. O endpoint de combined commit status não devolveu entradas.
- O run #236/#237 registou aviso de descontinuação Node.js 20 para `actions/checkout@v4`, `actions/setup-python@v5` e `actions/upload-artifact@v4`. A modernização Node 24 e a auditoria `pip-audit` propostas na PR #25 ainda não estão integradas.

- Metadata da branch `main`: `protected=false`; endpoint de rulesets: lista vazia. O GET detalhado de branch protection devolveu HTTP 403 por permissões da integração; a metadata confirma que não há protecção formal activa.
- PR #32: head `4d4480b7383e138765a51615df2fccc0b80912ab`, push CI #222 [46356386958](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46356386958) SUCCESS; stacked sobre #28.
- PR #34: head `c20697094c5dc03071b8753e345b0161da9b7c87`, PR CI #225 [46564140715](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46564140715) SUCCESS; aberta e não integrada.
- PR #35: head `6a2eb53f3dc9e7a4acd7c112481962ebdc98d04a`, push CI #234 [46763920143](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46763920143) SUCCESS; draft e stacked sobre #32. A descrição da PR foi reconciliada em 02-12-2026 para registar o run #234 SUCCESS.
- Windows CI #237 [46798058914](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46798058914): **SUCCESS** no head documental `d9997756611f73fc83e874987e7e7c7fe4b3f4d4`; **87 passed, 14 warnings** em 4,24 s; compileall, PowerShell, installer, imports, Tk, PyInstaller, metadados EXE, startup, ZIP, verificação independente e upload: PASS. ZIP SHA-256 `d06e2a2f7e1217a2168aa1572abc85eeb2de96fc27009e4a1e5f87126fcee328`; artefacto temporário [#15564338382](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46798058914/artifacts/15564338382), 53.180.891 bytes; digest `fb89a1d4cdc916de0cd7912dd7227a656d193292fd50185665c452d5787fe0f7`.
- Nova frente independente: `fix/numeric-editor-reject-nonfinite-20261202`, PR #36. A correcção de `clamp()`/validação de valores não finitos e os testes de regressão estão implementados nesta branch. A alteração permanece apenas nesta branch; não faz parte da main.
- Windows CI #236 [46797668878](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46797668878): **SUCCESS** no head `e2bb13cf06ebd1b519954b13bbd6bcf9484af41f`; **87 passed, 14 warnings** em 4,13 s. `pip check`, `compileall`, PowerShell acceptance validator, installer smoke, imports, construção Tk, PyInstaller, metadados EXE, arranque empacotado, ZIP, verificação independente e upload: PASS. ZIP SHA-256 `8b67924c00eedc641dfa005dc362f591b3ad127eaba25732c2c80ef4d341d04b`; artefacto temporário [#15563604081](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46797668878/artifacts/15563604081), 53.183.192 bytes, digest `ffdfe8e8b12eaa6f395a6cef2d91f2e0630e7405c300b4a6e384b38b124b10c7`. Não fazem parte da main.


- Main histórica após PR #23: `6670fd2e4b89303927fb0b1915b919f54e3f298c`; main revalidada em 02-12-2026: `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`.
- PR #18 — [strict JSON/profile loading](https://github.com/AndreVazao/ecu-pro-tune/pull/18): integrada em 26-11-2026 no commit `1fae378641740ab9ca61900dc3f24df5c514d885`; CI Windows run [45499716011](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45499716011) SUCCESS; 75 testes passaram.
- PR #21 — [Scheduler diagnostics](https://github.com/AndreVazao/ecu-pro-tune/pull/21): integrada; CI #181 SUCCESS, 73 testes PASS.
- PR #22 — [dashboard RPM + load](https://github.com/AndreVazao/ecu-pro-tune/pull/22): integrada; CI #182 SUCCESS, 77 testes PASS.
- PR #23 — [Scheduler GUI](https://github.com/AndreVazao/ecu-pro-tune/pull/23): integrada; CI #183 SUCCESS, 78 testes PASS. Main push CI #45761702198 em execução neste checkpoint.
- A proteção formal de `main` não foi reavaliada nesta ronda.
- Issues independentes abertas: não reavaliadas neste checkpoint.
- CI main: run [45049828933](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45049828933) SUCCESS; run #155 [45049828933](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45049828933) foi revalidado: 59 testes passaram em 0.23s; build/package gates também SUCCESS.
- Releases: lista vazia. A listagem de tags não foi suportada pelo endpoint/fetch utilizado; tags não ficam confirmadas nesta ronda.
- Dependências: `requirements.txt` tem versões parcialmente fixadas e ranges, mas não existe lockfile completo identificado.

## Critérios objetivos para ECU Pro Tune 0.1.0

### Gate A — Core e segurança de dados

- [x] Strict JSON loading integrado pela PR #18; rejeita constantes não standard e floats não finitos.
- [ ] Completar cobertura de regressão nos fluxos de leitura/escrita de perfis, mapas e backups; PRs #27, #30 e #34 ainda não integradas.
- [ ] Validar em Windows de utilizador os cenários de colisão, falha de escrita, recuperação e permissões do directório de dados.
- [ ] Rever a integração final das correcções de persistência e restauro antes de declarar o core estável.

### Gate B — UX e operação desktop

- [x] Modos Performance e Showcase.
- [x] Dashboard de simulação com RPM e load em séries distintas, escalas explícitas e janela nominal de 36 s.
- [x] Regressão de renderização confirma que RPM e LOAD são desenhados como séries independentes por `_draw_chart()` (PR #38).
- [x] Scheduler disponível na GUI para listar, criar, actualizar a listagem e cancelar agendamentos; callbacks apenas simulados e sem edição de entradas.
- [ ] Completar o fluxo de mapas: guardar, listar, carregar e associar explicitamente o mapa ao perfil; PRs #28/#32/#33/#35 permanecem em stack.
- [ ] Executar aceitação interactiva dos 15 casos em Windows real; não aceitar relatórios sintéticos como prova.

### Gate C — Instalação e distribuição

- [x] Installer smoke em runner Windows.
- [x] CI verifica Python 3.11, dependências, imports, construção Tk, PyInstaller, metadados EXE, arranque breve, ZIP, manifest e SHA-256.
- [ ] Instalar e operar o pacote num Windows de utilizador final, incluindo extracção em caminho com espaços e operação prolongada.
- [ ] Relatório manual real 15/15 PASS e gate de prontidão da mesma versão.
- [ ] Rever release notes, pacote e checksum; publicar apenas após aprovação explícita.

### Gate D — Segurança e limites de produto

- [x] Código/documentação mantêm a aplicação em gestão, visualização e simulação; sem driver de escrita física ou rotina de flash.
- [ ] Integrar a modernização de Actions para Node 24 e a auditoria contínua de dependências proposta na PR #25; o workflow actual ainda emite aviso Node.js 20.
- [ ] Resolver a governação da main: metadata actual `protected=false`, rulesets vazios; não alterar protecções sem aprovação explícita.
- [ ] Aprovar um plano de persistência em `%LOCALAPPDATA%\\ECUProTune`, compatibilidade com dados existentes, backup e migração antes de alterar caminhos.
- [ ] Qualquer futura integração ECU exige autorização explícita, arquitectura isolada, fail-closed, bancada identificada e plano de validação próprio; não é requisito implícito da versão simulada.

## Próximas frentes independentes

1. **Revisão e integração controlada da PR #36:** CI #236 e #237 passaram com 87 testes; falta revisão humana. A alteração permanece fora da main.
2. **Reconciliar o stack de mapas:** #28 → #32 → #35, com #33 como resolver explícito; validar a base de cada PR antes de qualquer integração.
3. **Fechar a integridade de dados:** rever #27, #30 e #34, mais a semântica local da #29; integrar apenas após revisão e CI do head final.
4. **Modernizar CI e dependências:** rever PR #25 (Actions Node 24, Dependabot e pip-audit); decidir lockfile/reprodutibilidade sem actualizar dependências silenciosamente.
5. **Persistência Windows:** preparar proposta de migração para `%LOCALAPPDATA%\\ECUProTune`, preservação e rollback; aguardar aprovação antes de alterar caminhos.
6. **Aceitação manual:** executar os 15 casos em Windows de utilizador final e registar evidências reais; não converter CI em aceitação manual.
7. **Release 0.1.0:** só depois dos gates A–C, revisão humana, relatório manual 15/15 PASS e aprovação explícita.

## Regra de conclusão

A prontidão 0.1.0 só é declarada quando os gates A–C estiverem satisfeitos, a aceitação manual real for 15/15 PASS, o relatório tiver evidência e o pacote/version/hash corresponderem. CI verde, preview, artefacto temporário ou testes sintéticos, isoladamente, não equivalem a release aceite. Não publicar tag/release nem iniciar hardware sem aprovação explícita.


## Extensão da aceitação manual — Scheduler GUI (PR #24)

- O plano passa a conter 15 casos; o novo caso 15 cobre criação, estado PENDENTE, cancelamento, conclusão do callback simulado e confirmação de que não ocorre qualquer acção física na ECU.
- Recorder, validator e harness de integração PowerShell acompanham os 15 IDs/títulos e os totais recalculados.
- A aceitação real continua PENDENTE até os 15 casos serem executados no Windows físico do utilizador e documentados; os relatórios sintéticos do CI não contam como aceitação.

## Correcção de regressões — lote 2 (14-12-2026)

A revisão da integração do lote 2 identificou regressões face à main do lote 1 (457fabbb0c4e3bc3d1abde4764b61ba5bdbd7310). A main de referência desta correcção é 106bce1b1f4128b16c0c4dc1da1d51aa80a263ab.

- Restaurar a gravação atómica de perfis: temporário único no directório de destino, escrita UTF-8, flush, fsync, fecho antes de replace e limpeza em falha; repor documento e três testes dedicados.
- Restaurar a protecção da acção Aplicar limites no editor: valores NaN/±Infinity e outros valores inválidos não podem escapar como excepção da interface; o editor apresenta erro e mantém os valores introduzidos.
- Restaurar o teste de regressão que prova que RPM e LOAD são desenhados como séries independentes, bem como os testes de finitude numérica e limites do core.
- Manter o plano de aceitação Windows com 15 casos em documento, recorder, validator e harness PowerShell. O caso 15 cobre Scheduler GUI exclusivamente em simulação.
- Preservar integralmente as funcionalidades do lote 2: gravação/listagem/carregamento de mapas, integração com o editor e ownership dos backups. A reconciliação não deve substituir ficheiros inteiros de funcionalidades posteriores por versões históricas.

A baseline observada pelo utilizador na main 106bce1 foi 154 testes; a expectativa após repor as 13 parametrizações/testes removidos é 167. Esta contagem só será declarada confirmada depois do CI da PR e do CI da nova main terminarem. Nenhuma aceitação manual Windows é inferida a partir do CI.

## 2026-12-14 — recuperação segura de backups na interface (PR #40)

- A interface de tuning distingue templates distribuídos em `configs/` de perfis do utilizador em `runtime/profiles/`; perfis restaurados são carregados apenas do armazenamento do utilizador.
- O fluxo de restauro apresenta a cópia disponível, pré-visualiza o destino e pede confirmação antes de criar ou substituir um perfil do utilizador.
- A substituição exige opção explícita; a publicação de novos perfis usa criação atómica sem sobrescrita concorrente.
- Temporários de restauro abandonados só são removidos quando correspondem ao padrão dedicado e ultrapassam a janela de segurança de 24 horas.
- A biblioteca local de mapas, a resolução explícita perfil→mapa e a validação local de perfis permanecem preservadas.
- Âmbito estritamente local/simulado: nenhum template distribuído é alterado; nenhuma comunicação, escrita ou flash ECU é executado.
