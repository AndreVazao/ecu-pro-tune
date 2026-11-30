# ECU Pro Tune — Roadmap global de prontidão

**Auditoria:** 29-11-2026 (UTC)  
**Repositório:** [AndreVazao/ecu-pro-tune](https://github.com/AndreVazao/ecu-pro-tune)  
**Branch principal confirmada:** `main`  
**SHA da main revalidada:** `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`  
**Versão declarada:** 0.1.0

Este documento acompanha o produto completo, não apenas uma PR ou branch. Os estados são baseados em código, documentação, API do GitHub e resultados de CI observados. «Implementado» não significa aceitação manual nem validação em ECU.

## Estado global

**Classificação:** protótipo desktop / demonstração simulada; ainda não aceite para release de utilizador final.

| Área | Estado | Evidência / lacuna |
|---|---|---|
| GUI desktop | Implementada | ttkbootstrap/Tk; CI constrói o dashboard; falta aceitação interativa em Windows de utilizador |
| Performance / Showcase | Implementados | Modos presentes na seleção e dashboard |
| Dashboard | Simulação local | RPM e load em séries distintas com escalas explícitas; janela nominal 36 s; sem telemetria real |
| Perfis e mapas | Parcialmente implementados | Main: carregar/validar perfis e arrays; PR #28 acrescenta gravação local. Ainda não há biblioteca GUI para listar/carregar mapas guardados. |
| Backup / rollback | Implementados | cópia/restauro, nomes seguros, backup sem sobrescrever no mesmo segundo e testes de backup corrompido |
| Scheduler | Core + GUI simulada | Gestão na GUI: listar, criar, refrescar e cancelar; não edita agendamentos. Callbacks simulados, sem escrita ECU. |
| Logs | Implementados | Rotação UTF-8; falhas de callback/storage do Scheduler registadas com traceback e retry pendente |
| Instalação | CI validado | smoke do instalador em Windows CI; instalação no PC de utilizador por confirmar |
| Build / pacote | CI validado | PyInstaller onedir, metadados Windows, ZIP, manifest e SHA-256 |
| Aceitação manual | PENDENTE | 14 casos na main; PR #24 propõe um 15.º caso; não existe relatório real 14/14 ou 15/15 PASS |
| Release publicada | NÃO | Página de releases verificada em 29-11-2026 devolveu lista vazia |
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
- [x] PR #18 de JSON estrito integrada na main; o carregamento de perfis/mapas usa o parser estrito.
- [ ] Testes de recuperação e integridade de dados abrangendo todos os fluxos de leitura/gravação relevantes.
- [x] Diagnóstico de falhas de Scheduler integrado na main; callbacks e erros de storage são registados.

### Gate B — UX e operação desktop

- [x] Modos Performance e Showcase.
- [x] Dashboard de simulação, navegação e painel de perfis/mapas.
- [ ] Aceitação interativa real: 14 casos na main; PR #24 propõe extensão para 15; não existe relatório de aceitação manual concluída.
- [x] Agendamento disponível na interface com listagem, criação, estado, cancelamento e feedback; execução do callback permanece explicitamente simulada.
- [x] Dashboard RPM + load e janela temporal corrigidos na main pela evolução #22; CI #182 reportou 77 testes PASS.

### Gate C — Instalação e distribuição

- [x] Installer smoke no runner Windows.
- [x] CI verifica dependências, imports, GUI construction, build PyInstaller, metadados EXE e arranque breve.
- [x] Empacotamento versionado e verificação independente de ZIP/manifest/SHA-256.
- [ ] Testes manuais de instalação, extração em caminho com espaços e operação prolongada em Windows de utilizador.
- [ ] Relatório de aceitação manual 14/14 PASS no estado atual da main; se PR #24 for integrada, reconciliar o gate para 15/15. Relatórios sintéticos não contam.
- [ ] Rever e aprovar release notes, pacote e checksum antes de qualquer publicação; publicar apenas com aprovação explícita.

### Gate D — Segurança e limites de produto

- [x] Código/documentação confirmam simulação e visualização; não foi observado caminho de escrita física ou flash.
- [x] CI e testes permanecem em fixtures, dados sintéticos e ambiente Windows de build.
- [ ] Avaliação de segurança/dependências e processo de atualização/release documentados com evidência.
- [ ] Qualquer integração futura com ECU exige autorização explícita, arquitetura isolada, fail-closed, bancada identificada e plano de validação próprio. Não é um critério para aceitar a versão simulada e não deve ser implementada implicitamente.

## Próximas frentes independentes

1. **Integridade de dados:** PR #27 corrige o overflow numérico no restauro de backups, mas continua aberta; a main mantém a falha até integração.
2. **Edição de mapas:** PR #28 implementa gravação local sem sobrescrita; CI #211 passou, mas a PR permanece draft e a persistência no diretório de uma instalação empacotada ainda não foi validada.
3. **CI e dependências:** PR #25 moderniza actions e acrescenta auditoria; ambas as execuções estão verdes, mas a PR continua draft.
4. **Scheduler:** PR #26 acrescenta cobertura da repetição após falha transitória; a semântica de retry está documentada, sem alteração de produção.
5. **Aceitação manual:** executar os casos reais em Windows de utilizador; não marcar PASS por inferência.

## Regra de conclusão

A prontidão 0.1.0 só é declarada quando os gates A–C estiverem satisfeitos, a aceitação manual real corresponder ao número de casos aprovado e todos forem PASS, o relatório tiver evidência e o pacote/versão/hash corresponderem. CI verde, preview, artefacto temporário ou testes sintéticos, isoladamente, não equivalem a release aceite. Não publicar tag/release nem iniciar hardware sem aprovação explícita.


## Atualização de evolução contínua — 29-11-2026

### Fluxo de guardar mapa local

- [x] Botão «Guardar mapa» ligado ao editor numérico.
- [x] Nome validado contra caracteres de caminho e nomes de dispositivos reservados do Windows.
- [x] Valores finitos e dentro do intervalo genérico atualmente suportado (-100..100) antes de guardar.
- [x] Publicação atómica sem sobrescrever; conflitos explícitos e ficheiros temporários limpos.
- [x] Testes de regressão para nome, valores, preservação de ficheiro e limpeza de temporários.
- [x] Mensagem de UI clarifica que guardar é operação local e não escreve na ECU.
- [x] Windows CI #214 no head actual: 114 testes PASS, 14 warnings; build PyInstaller, startup smoke, ZIP, verificação independente e upload PASS.
- [ ] Revisão/integração da PR #28 e aceitação interactiva no Windows de utilizador.

A implementação está na branch `feat/map-editor-safe-save-20261129`, PR #28; não está na main. O CI confirma a construção e os testes, não a persistência no diretório de uma instalação protegida.

### Revalidação global — 29-11-2026

- Branch principal confirmada dinamicamente: `main`; SHA `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`.
- Inventário de branches: 29 no total (main + 28 branches adicionais observadas).
- PRs abertas: #24, #25, #26, #27 e #28; nenhuma foi integrada nesta execução.
- Issues independentes abertas: 0.
- Releases públicas: 0; a página de releases devolveu lista vazia. Tags não foram confirmadas nesta consulta.
- PR #24: Windows CI #207 SUCCESS; o plano de aceitação de 15 casos continua em branch, não na main.
- PR #25: Windows CI #208 e Dependency Security Audit #1 SUCCESS; `pip-audit` não encontrou vulnerabilidades conhecidas nas dependências declaradas no head auditado.
- PR #26: Windows CI #209 SUCCESS; teste adicional de retry do Scheduler.
- PR #27: Windows CI #210 SUCCESS; 80 testes PASS; corrige `1e999`/`-1e999` no restauro. A main continua vulnerável a este caso até integração.
- PR #28: Windows CI #214 SUCCESS no head `d77720aadea24a79246ce7b7d03c06863e2dcae2`; 114 testes PASS em 3,57 s, 14 warnings; PyInstaller, arranque empacotado, ZIP, verificação independente e upload PASS. ZIP SHA-256 `59d0aa9bd75638b2120006c185bf414e946096daba5a7a74488fd0cbbd7e6561`; artefacto temporário ID `15291904428`, digest `f56e8bc71b83bfaa38cec3d8ef5adedd4c896fc1b5c67b50f218f6a2a2f086e4`, expira em 13-12-2026. Run #211 anterior passou com 93 testes no primeiro head.
- Main Windows CI run #200 [45761769528](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45761769528): **SUCCESS** no SHA `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`; 78 testes PASS, 14 warnings; instalador, Tk, PyInstaller, metadados, arranque empacotado, ZIP, verificação independente e upload PASS. Artefacto temporário ID `15089144559`, ZIP SHA-256 `fb8f904bf5b30bd62a5f2c0b76870ede1ea2406e75b9ae1010112292d6c1917b`, digest do artefacto `5a24ae613064768531b82d09d4a880d46d3766ec3cec81928dd0ef75c7045800`.
- O workflow da main continua em `windows-ci.yml` com actions v4/v5; a modernização Node 24 existe apenas na PR #25. O aviso de depreciação Node 20 continua no run #200 e nos runs das PRs baseadas na main.
- Não foram encontradas reviews humanas registadas nas PRs #24–#28 nesta revalidação.
- `requirements.txt` contém ranges parcialmente abertos; não foi identificado lockfile completo.
- `ECUManager.apply_profile()` apenas carrega o perfil, valida referências de mapas e regista uma mensagem de sucesso; não aplica dados a uma ECU. O nome/log devem ser clarificados antes de qualquer integração de hardware.

### Decisão arquitectural pendente — localização dos dados do utilizador

`src/utils/paths.py` deriva `PROJECT_ROOT` de `__file__` e coloca `CONFIGS_DIR`, `MAPS_DIR`, `BACKUPS_DIR` e `RUNTIME_DIR` debaixo dessa raiz. No pacote PyInstaller onedir, `__file__` pode resolver para a árvore interna da aplicação (`_internal`). Ainda não existe evidência de aceitação que confirme escrita persistente em instalação protegida, nem que os dados sobrevivam à substituição/actualização do pacote.

Proposta para avaliação, não implementada: separar recursos de demonstração/read-only dos dados do utilizador e guardar os dados mutáveis numa localização de utilizador, por exemplo `%LOCALAPPDATA%\\ECUProTune`, com migração compatível e cópia de segurança. Esta alteração muda a localização dos dados existentes; exige decisão/aprovação e plano de migração antes de qualquer implementação. Até lá, a PR #28 grava em `MAPS_DIR` actual e esta limitação permanece aberta.

## Revalidação global — 30-11-2026

### Estado do repositório

- Branch principal/default confirmada: `main`; SHA `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`.
- Inventário revalidado: 31 branches no total (incluindo main), 7 PRs abertas (#24–#30), 0 issues independentes abertas e 0 GitHub Releases publicadas.
- `main` devolve `protected=false`; endpoint de regras devolveu lista vazia. Não há proteção de branch nem ruleset activo confirmado. Nenhuma configuração foi alterada.
- O workflow presente na main é `.github/workflows/windows-ci.yml`; a auditoria de dependências e Dependabot estão propostas na PR #25, ainda não integradas.
- `requirements.txt` mantém intervalos parcialmente abertos; não foi identificado lockfile completo.
- A página de Releases devolveu lista vazia. Tags não foram confirmadas nesta ronda.

### CI e PRs revalidadas

- Main SHA `574813fb`: Windows CI run [#200](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45761769528) **SUCCESS**, 78 testes PASS, 14 warnings; build, EXE, ZIP, verificação independente e artefacto PASS.
- PR #24: Windows CI #207 SUCCESS; 78 testes PASS. O caso 15 continua a exigir aceitação manual real.
- PR #25: Windows CI #208 SUCCESS; Dependency Security Audit #1 SUCCESS; `pip-audit --strict` reportou `No known vulnerabilities found` para as dependências declaradas naquele head.
- PR #26: Windows CI #209 SUCCESS; 79 testes PASS.
- PR #27: Windows CI #210 SUCCESS; 80 testes PASS. A correcção do overflow JSON ainda não está na main.
- PR #28: Windows CI #216 SUCCESS no head funcional; 114 testes PASS. O head documental `821805de20e7ca7742d6d19b446c53e584a9441d` foi validado no Windows CI [#220](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46344486907): SUCCESS, 114 testes PASS, 14 warnings em 3,99 s; build, EXE, ZIP, verificação independente e upload PASS. A gravação local de mapas ainda não está na main.
- PR #29: Windows CI #217 SUCCESS; 79 testes PASS. A mensagem enganadora de `apply_profile()` foi corrigida no branch, não na main. O head documental `5a26c0890796d8ff1e8ed91cdad60a41a68e163a` passou no Windows CI [#219](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/46344281152): SUCCESS, 79 testes PASS, 14 warnings em 4,38 s; build e pacote PASS.
- PR #30: Windows CI #218 SUCCESS; 81 testes PASS, 14 warnings; instalador, Tk, PyInstaller, arranque empacotado, ZIP, verificação independente e upload PASS. A gravação de perfis usa temporário único, `flush/fsync`, substituição atómica e limpeza em falhas.
- As PRs #24–#30 permanecem abertas; não há reviews humanas registadas nesta revalidação. Nenhuma foi integrada.

### Riscos e decisões

- **Falha confirmada na main:** `RollbackManager.restore_backup()` ainda aceita overflow numérico como `1e999`; PR #27 corrige o parser, mas aguarda integração.
- **Semântica enganadora na main:** `ECUManager.apply_profile()` ainda regista "Profile applied successfully", embora apenas valide referências locais; PR #29 corrige a mensagem, mas aguarda integração.
- **Persistência do instalador:** `PROJECT_ROOT` deriva de `__file__`; em PyInstaller onedir, dados mutáveis podem ficar sob a árvore interna. A migração para `%LOCALAPPDATA%\\ECUProTune` continua proposta, sem alteração de caminhos, à espera de plano de compatibilidade e aprovação.
- A PR #28 grava mapas localmente sem sobrescrita; ainda falta listar/carregar mapas guardados na GUI.
- A aceitação manual Windows continua pendente: 14 casos na main; PR #24 propõe 15. Não existe relatório real 14/14 ou 15/15 PASS.
- Não existe release pública; artefactos CI são temporários e não equivalem a instalação aceite no PC do utilizador.

### Próximas frentes

1. Reconciliar as PRs de integridade e semântica (#27 e #29) antes de qualquer release.
2. Concluir o fluxo de biblioteca de mapas (listar/carregar) sem migrar armazenamento.
3. Preparar plano de dados persistentes/actualização para Windows e aguardar aprovação antes de alterar caminhos.
4. Obter aceitação manual real no Windows com o número de casos aprovado.
5. Manter hardware, firmware, flashing e escrita ECU fora do âmbito desta versão.
