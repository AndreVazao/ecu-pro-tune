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
| Perfis e mapas | Implementados | JSON, editor numérico, validação e carregamento; validação manual pendente |
| Validação de entrada numérica | Correção em PR #36 | Rejeição de NaN/±Infinity e inteiros fora da representação finita; CI #236 PASS (87 testes), ainda não integrada |
| Backup / rollback | Implementados | cópia/restauro, nomes seguros, backup sem sobrescrever no mesmo segundo e testes de backup corrompido |
| Scheduler | Core + GUI simulada | Gestão de agendamentos na GUI: listar, criar, atualizar e cancelar; callbacks apenas simulados, sem escrita ECU |
| Logs | Implementados | Rotação UTF-8; falhas de callback/storage do Scheduler registadas com traceback e retry pendente |
| Instalação | CI validado | smoke do instalador em Windows CI; instalação no PC de utilizador por confirmar |
| Build / pacote | CI validado | PyInstaller onedir, metadados Windows, ZIP, manifest e SHA-256 |
| Aceitação manual | PENDENTE | 14 casos; não existe relatório de aceitação real 14/14 PASS no repositório |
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
- Metadata da branch `main`: `protected=false`; endpoint de rulesets: lista vazia. O GET detalhado de branch protection devolveu HTTP 403 por permissões da integração; a metadata confirma que não há protecção formal activa.
- PR #32: head `4d4480b7383e138765a51615df2fccc0b80912ab`, push CI #222 [46356386958](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46356386958) SUCCESS; stacked sobre #28.
- PR #34: head `c20697094c5dc03071b8753e345b0161da9b7c87`, PR CI #225 [46564140715](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46564140715) SUCCESS; aberta e não integrada.
- PR #35: head `6a2eb53f3dc9e7a4acd7c112481962ebdc98d04a`, push CI #234 [46763920143](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46763920143) SUCCESS; draft e stacked sobre #32. A descrição da PR foi reconciliada em 02-12-2026 para registar o run #234 SUCCESS.
- Nova frente independente: `fix/numeric-editor-reject-nonfinite-20261202`, PR #36. A correcção de `clamp()`/validação de valores não finitos e os testes de regressão estão implementados nesta branch; - Windows CI #236 [46797668878](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46797668878): **SUCCESS** no head `e2bb13cf06ebd1b519954b13bbd6bcf9484af41f`; **87 passed, 14 warnings** em 4,13 s. `pip check`, `compileall`, PowerShell acceptance validator, installer smoke, imports, construção Tk, PyInstaller, metadados EXE, arranque empacotado, ZIP, verificação independente e upload: PASS. ZIP SHA-256 `8b67924c00eedc641dfa005dc362f591b3ad127eaba25732c2c80ef4d341d04b`; artefacto temporário [#15563604081](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46797668878/artifacts/15563604081), 53.183.192 bytes, digest `ffdfe8e8b12eaa6f395a6cef2d91f2e0630e7405c300b4a6e384b38b124b10c7`. Não fazem parte da main.


- Main atual: `6670fd2e4b89303927fb0b1915b919f54e3f298c` após integração de PR #23 em 26-11-2026.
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

- [x] Perfil/mapa/backup/scheduler com validação básica e testes de regressão existentes.
- [x] Backup/restauro com validação de caminho e preservação de backup inválido.
- [ ] PR #18 de JSON estrito integrada, com CI verde no head final.
- [ ] Testes de recuperação e integridade de dados abrangendo todos os fluxos de leitura/gravação relevantes.
- [ ] Diagnóstico de falhas de scheduler verificável em logs (branch independente em curso).

### Gate B — UX e operação desktop

- [x] Modos Performance e Showcase.
- [x] Dashboard de simulação, navegação e painel de perfis/mapas.
- [ ] Aceitação interativa dos 14 casos em Windows real.
- [x] Agendamento disponível na interface com listagem, criação, estado, cancelamento e feedback; execução do callback permanece explicitamente simulada.
- [ ] Corrigir discrepâncias de UI documentadas/confirmadas durante revisão (por exemplo, a legenda do gráfico afirma RPM + load, mas o histórico desenhado contém apenas RPM; a duração indicada também deve corresponder à cadência real).

### Gate C — Instalação e distribuição

- [x] Installer smoke no runner Windows.
- [x] CI verifica dependências, imports, GUI construction, build PyInstaller, metadados EXE e arranque breve.
- [x] Empacotamento versionado e verificação independente de ZIP/manifest/SHA-256.
- [ ] Testes manuais de instalação, extração em caminho com espaços e operação prolongada em Windows de utilizador.
- [ ] Relatório de aceitação manual 14/14 PASS; o gate não pode ser satisfeito por relatório sintético.
- [ ] Rever e aprovar release notes, pacote e checksum antes de qualquer publicação; publicar apenas com aprovação explícita.

### Gate D — Segurança e limites de produto

- [x] Código/documentação confirmam simulação e visualização; não foi observado caminho de escrita física ou flash.
- [x] CI e testes permanecem em fixtures, dados sintéticos e ambiente Windows de build.
- [ ] Avaliação de segurança/dependências e processo de atualização/release documentados com evidência.
- [ ] Qualquer integração futura com ECU exige autorização explícita, arquitetura isolada, fail-closed, bancada identificada e plano de validação próprio. Não é um critério para aceitar a versão simulada e não deve ser implementada implicitamente.

## Próximas frentes independentes

0. **Integridade do editor numérico:** PR #36 passou Windows CI #236 (87 testes); aguarda revisão humana antes de qualquer integração.

1. **Revisão de integridade de dados:** PR #18 integrada; ampliar testes de recuperação e integridade em todos os fluxos de leitura/gravação.
2. **Diagnóstico operacional:** PR #21 integrada; strict JSON e logging de callback/storage estão na main, com 73 testes PASS no CI #181.
3. **Correção UX do dashboard:** tornar legenda e janela temporal do gráfico RPM precisas, ou implementar a segunda série de load com escala explicitamente definida e testes.
4. **Scheduler UX:** PR #23 integrada; próxima melhoria é validação interativa e usabilidade em Windows real.
5. **Aceitação manual:** executar e registar os 14 casos em Windows real quando o ambiente estiver disponível; não marcar PASS por inferência.

## Regra de conclusão

A prontidão 0.1.0 só é declarada quando os gates A–C estiverem satisfeitos, a aceitação manual real for 14/14 PASS, o relatório tiver evidência e o pacote/version/hash corresponderem. CI verde, preview, artefacto temporário ou testes sintéticos, isoladamente, não equivalem a release aceite. Não publicar tag/release nem iniciar hardware sem aprovação explícita.
