# ECU Pro Tune — Roadmap global de prontidão

**Auditoria:** 08-12-2026 (UTC)  
**Repositório:** [AndreVazao/ecu-pro-tune](https://github.com/AndreVazao/ecu-pro-tune)  
**Branch principal:** `main`  
**SHA da main confirmado nesta auditoria:** `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`  
**Último commit da main:** 26-11-2026 05:27:54 UTC  
**Versão declarada:** 0.1.0

> Este roadmap descreve o estado integrado em `main` separadamente das alterações que continuam em Pull Requests. Um check verde numa branch não significa que o código esteja integrado, nem que tenha sido aceite manualmente. Os estados abaixo são limitados às evidências consultadas nesta auditoria.

## 1. Estado global do produto

**Classificação actual:** protótipo desktop de gestão, edição local e simulação; não aceite para distribuição final e sem integração física ECU.

| Área | Estado em main | Evidência / limite |
|---|---|---|
| GUI desktop | Implementada | Python/Tkinter/ttkbootstrap; construção da GUI verificada em CI. Aceitação interativa no Windows real continua pendente. |
| Modos Performance / Showcase | Implementados | Modos presentes na aplicação. |
| Dashboard | Simulação | RPM, LOAD e restantes indicadores são dados simulados; não existe telemetria ECU real. |
| Gráficos RPM / LOAD | Implementados na main | PR #22 integrada; séries independentes. PR #38 acrescenta teste de regressão numa branch, ainda não integrada. |
| Perfis JSON | Implementados | Gestão local de perfis e validação. Escrita atómica/collision-safe adicional está na PR #30, não integrada. |
| Editor de mapas | Implementado | Editor numérico local. Guardar mapas sem sobrescrita está na #28; biblioteca na #32; integração perfil/mapa na #35; ainda não integradas. |
| Resolução explícita perfil → mapa | Parcial / em desenvolvimento | #33, #35, #40 e #41 são alterações de branches. A #41 corrige precedência e ambiguidade, mas ainda não tem CI no seu SHA. |
| Backup / rollback | Core existente | PR #17 integrada. Isolamento entre templates e perfis do utilizador na #39; interface de recuperação na #40; não integradas. |
| Scheduler | Core e GUI de simulação | PR #21 e #23 integradas. A GUI gere agendamentos simulados; não executa escrita ECU. Recuperação de callbacks tem testes adicionais na #26, não integrada. |
| Logging | Implementado | Diagnóstico de Scheduler integrado na #21. |
| Validação numérica | Base implementada | Correcção de NaN/Infinity e inteiros extremos na #36, CI aprovado na branch, ainda não integrada. |
| Instalação Windows | Smoke test automatizado | CI executa instalador e valida ambiente virtual. Instalação real numa máquina de utilizador não comprovada. |
| Build Windows | CI validado | PyInstaller `onedir`, metadados do EXE, arranque curto, ZIP, manifesto e SHA-256. |
| Dependências reproduzíveis | Incompleto | `requirements.txt` contém ranges e pins; não foi identificado lockfile completo na main. |
| Aceitação manual Windows | PENDENTE | Plano contém 14 casos; não existe evidência de relatório real 14/14 PASS. |
| Release pública | NÃO PUBLICADA | GitHub Releases devolveu lista vazia nesta auditoria. |
| Hardware ECU | FORA DO ÂMBITO | Não foi observado driver de comunicação, escrita física, flashing ou programação ECU. |

**Regra de leitura:** “Implementado em main” significa que existe código integrado. Não significa aceitação manual, compatibilidade universal, prontidão de produção ou validação em veículo.

## 2. Estado da main e histórico integrado

SHA de `main` confirmado: `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`.

PRs relevantes integradas desde 22-11:

| PR | Funcionalidade integrada | Evidência histórica |
|---|---|---|
| #18 | JSON estrito e rejeição de valores JSON não standard | Merge 26-11; CI Windows run [45499716011](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/45499716011), 75 testes PASS |
| #21 | Diagnóstico de falhas do Scheduler e preservação JSON | Merge 26-11; CI #181, 73 testes PASS |
| #22 | Histórico RPM/LOAD com escalas e janela temporal corrigidas | Merge 26-11; CI #182, 77 testes PASS |
| #23 | Gestão simulada do Scheduler na GUI | Merge 26-11; CI #183, 78 testes PASS |

O último commit da main corresponde à conclusão documental da integração da GUI do Scheduler. Não há evidência de commits de integração posteriores a 26-11 no SHA auditado.

### Documentação de referência na main

- `README.md`: descrição funcional, instalação, build e limites de segurança.
- `docs/WINDOWS_INSTALL.md`: instalação Windows com Python 3.11 x64 e FFmpeg opcional.
- `docs/ACCEPTANCE_TEST_WINDOWS.md`: 14 casos de aceitação manual.
- `docs/RELEASE_PACKAGING.md`: pacote PyInstaller onedir, manifesto e verificação SHA-256.
- `scripts/check_release_readiness.ps1`: gate que exige pacote íntegro e relatório manual 14/14 PASS.

## 3. Estado actual do GitHub — snapshot desta auditoria

| Indicador | Resultado observado |
|---|---:|
| Branch principal | `main` |
| Branches devolvidas na primeira página da API | 43 |
| Pull Requests abertas | 16 no snapshot anterior à criação desta PR; 17 incluindo a própria #43 |
| Issues independentes abertas | 0 |
| GitHub Releases publicadas | 0 |
| SHA da main | `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee` |

A listagem de branches devolveu 43 entradas nesta consulta. Este número é um snapshot da API, não uma garantia de que não existam alterações posteriores.

### Pull Requests abertas — evidência de CI por SHA

Os checks abaixo foram consultados nos SHA head das PRs. “Sem checks” significa que a API não devolveu check runs para aquele SHA; não significa que os testes falharam.

| PR | Âmbito | Estado observado no head consultado |
|---|---|---|
| #42 | Abranger branches de manutenção e PRs empilhadas no Windows CI | 2 execuções SUCCESS no SHA `6b7be7f3796457eb087bfb0a99eb06f4cb7ce957`: push [#265](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/47735438101) e pull_request [#266](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/47735449463). PR Draft, não integrada. |
| #41 | Precedência da referência explícita de mapa e rejeição de ambiguidade | 0 checks no SHA `62448326ce6ae3de84a627a53699bdd46c92915e`. CI pendente; não classificar como PASS nem FAIL. |
| #40 | Interface de recuperação de backups/perfis | Windows CI SUCCESS no SHA `f4559d8fe1f1c17a4cf09c1ca9ab23c10939df49`; execução #264, 110 testes PASS. Draft, não integrada. |
| #39 | Ownership de perfis e backups | Windows CI SUCCESS no SHA `5e4733932d2f47f164c1ccacf41cacf3a0979f7e`; execução #244, 99 testes PASS. Existiu uma execução anterior cancelada. Draft, não integrada. |
| #38 | Regressão do gráfico RPM/LOAD | Windows CI SUCCESS no SHA `dbc0a234f456715fb3d5f0bb5cbd28db4615e8c3`; 79 testes PASS. Não integrada. |
| #37 | Auditoria de migração de persistência Windows | 0 checks no head consultado. Documento de auditoria, não migração executada. Draft. |
| #36 | Rejeição de NaN/Infinity e valores numéricos extremos | Windows CI SUCCESS no SHA `d63702b8cf062ae639dcaaa9d2d31b0019fd7f49`; não integrada. |
| #35 | Integração perfil/mapa no editor | Windows CI SUCCESS no SHA `6a2eb53f3dc9e7a4acd7c112481962ebdc98d04a`; stacked sobre #32. |
| #33 | Resolver antigo de referências de mapa | Windows CI SUCCESS no SHA `8d97c47aae1a97d0fcb5cf8739176207877124bb`; sobrepõe-se parcialmente ao contrato mais estrito desenvolvido em #35/#41. |
| #32 | Biblioteca local de mapas | Windows CI SUCCESS no SHA `4d4480b7383e138765a51615df2fccc0b80912ab`; uma execução anterior foi cancelada. Stacked sobre #28. |
| #30 | Escrita atómica e collision-safe de perfis | Windows CI SUCCESS no SHA `f9f522ed3f183482a82fbbb31b58e3f72930a9eb`; não integrada. |
| #29 | Clarificar validação de referências locais sem aplicar calibração | Windows CI SUCCESS no SHA `5a26c0890796d8ff1e8ed91cdad60a41a68e163a`; Draft. |
| #28 | Gravação local segura de mapas | Windows CI SUCCESS no SHA `099d62cdc6abf67551886c2e893798ebc9b70339`; não integrada. |
| #26 | Recuperação de callbacks transitórios do Scheduler | Windows CI SUCCESS no SHA `7af70f6930c3eef55d3ad23a59c6166502cf62f7`; não integrada. |
| #25 | Modernização de GitHub Actions e auditoria de dependências | Windows CI e auditoria de vulnerabilidades SUCCESS no SHA `5bcba1da7388cfaae7d416eb7c0db65719701086`; não integrada. |
| #24 | Aceitação GUI do Scheduler | Windows CI SUCCESS no SHA `0a6d1bdb03576ecb9d37e4df93bf704ca99a13df`; aceitação manual real continua pendente. |

Os resultados de PRs empilhadas não devem ser somados como se fossem um único build integrado. Cada PR tem uma base e um conjunto de commits próprios.

## 4. Infraestrutura CI — PR #42 versus PR #41

A PR #42 altera `.github/workflows/windows-ci.yml` para:

- incluir pushes em `fix/**`, `test/**`, `chore/**` e `docs/**`;
- remover o filtro de branches de destino do evento `pull_request`, permitindo validar PRs dirigidas a branches de trabalho;
- manter `permissions: contents: read`.

O SHA `6b7be7f3796457eb087bfb0a99eb06f4cb7ce957` foi validado em dois eventos distintos:

- Push: run [47735438101](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/47735438101), SUCCESS.
- Pull request: run [47735449463](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/47735449463), SUCCESS.

**Limite importante:** a #42 continua aberta e Draft, com base em `main`. A alteração do workflow não está na base actual da #41, que aponta para `feature/rollback-restore-ui-20261205`. Por isso, a #41 continua sem check runs no seu head. Os dois PASS da #42 validam a alteração de infraestrutura no SHA da #42; não validam o código funcional da #41.

Próximo passo CI: disponibilizar a configuração nova numa branch de integração derivada da cadeia #39 → #40 → #41 e confirmar que o workflow corre no SHA funcional exacto. Não alterar `main` directamente nem declarar a #41 validada antes dessa execução.

## 5. Persistência, perfis e mapas — integração pendente

### Cadeia de recuperação

- #39 separa backups de templates distribuídos e perfis pertencentes ao utilizador; restaura para a área de perfis do utilizador.
- #40 acrescenta interface de selecção, pré-visualização, confirmação de sobrescrita e recuperação.
- #41 corrige um problema encontrado na auditoria: arrays numéricos embutidos no perfil não podem sobrepor a referência explícita `map`; referências inválidas não devem fazer fallback silencioso. Perfis legacy sem `map` mantêm compatibilidade.

Estas PRs continuam abertas e empilhadas. Não estão integradas em `main`.

### Cadeia de mapas

- #28 grava mapas localmente sem sobrescrita acidental.
- #32 lista e carrega mapas da biblioteca local.
- #35 liga a referência explícita de mapa ao editor de perfil e recusa selecção arbitrária quando existem várias tabelas.
- #33 contém um resolver concorrente/mais antigo e precisa de decisão de reconciliação.

### Lacunas a resolver antes de integração

1. Unificar o schema de mapa e a validação de valores, incluindo limites e números finitos.
2. Definir o comportamento para mapas com múltiplas tabelas: selector explícito e persistido ou rejeição clara; nunca escolher a primeira por acaso.
3. Completar o round-trip mapa → editor → perfil, gravando a associação explícita e voltando a carregá-la sem ambiguidade.
4. Preservar ownership de perfis restaurados (`user_owned=True`) em todos os caminhos da interface.
5. Testar colisões, referências inexistentes, JSON inválido, symlinks, interrupção e recuperação com o conjunto integrado.
6. Reconciliar a #33 com #35/#41 antes de fechar qualquer PR como superseded; preservar branches e histórico.

## 6. Scheduler, dashboard e logging

- Scheduler integrado oferece gestão simulada de agendamentos na GUI. Não executa calibração nem escreve na ECU.
- Diagnóstico de falhas do Scheduler foi integrado na #21.
- Recuperação de callback após falha transitória está na #26 e não está integrada.
- Dashboard integrado mostra dados simulados; RPM e LOAD são séries independentes desde #22.
- #38 adiciona teste de regressão do desenho do gráfico, mas continua fora da main.
- A aceitação prolongada e interativa da GUI no Windows real permanece pendente.

## 7. Windows, dependências e distribuição

### Ambiente documentado

- Windows 10/11 x64.
- Python 3.11 x64 e Python Launcher.
- FFmpeg opcional para a GUI e sons WAV fallback.
- Instalação através de `install_ecu_pro_tune.bat`.
- Testes através de `ecu_test.bat`.
- Build através de `build_exe.bat`.

### Dependências na main

```text
ttkbootstrap>=1.10.1
matplotlib>=3.8.0,<3.10
numpy==1.26.4
playsound==1.2.2
pydub>=0.25.1
Pillow>=10.0.0
pytest>=8.0.0
```

O ficheiro contém versões fixas e intervalos, mas não constitui um lockfile completo. A PR #25 trata da modernização das Actions e auditoria de dependências, ainda sem integração.

### Empacotamento

O pacote PyInstaller é `onedir`: o EXE depende dos restantes recursos e da pasta `_internal`. O CI verifica metadados de versão, arranque breve, ZIP, manifesto e SHA-256. O artefacto de CI é temporário e não equivale a uma release pública nem à instalação aceite numa máquina de utilizador.

## 8. Aceitação manual Windows — 14 casos

O plano oficial está em `docs/ACCEPTANCE_TEST_WINDOWS.md`. Inclui instalação limpa, ambiente virtual incompatível, FFmpeg ausente, arranque/versão, dashboard, navegação, perfis/mapas, backup/restore, launcher de testes, build local, metadados EXE, extracção em caminho com espaços, integridade do ZIP e limite de segurança.

O workflow testa scripts e relatórios sintéticos do validador. Isso verifica a ferramenta de registo, não executa os 14 testes de GUI no computador do utilizador.

**Estado: 14/14 manual real PENDENTE.** Só um relatório recolhido numa máquina Windows real, validado e revisto, pode satisfazer este gate.

## 9. Critérios de prontidão ECU Pro Tune 0.1.0

### Gate A — Integridade de dados

- [x] JSON estrito integrado (#18).
- [x] Base de backup/rollback integrada (#17).
- [ ] Escrita de perfis atómica e collision-safe integrada e validada.
- [ ] Ownership de templates e perfis do utilizador consolidado (#39/#40).
- [ ] Recuperação com UI, sem sobrescrita acidental e com testes integrados (#40/#41).
- [ ] Contrato mapa↔perfil unificado e round-trip completo (#28/#32/#35/#41).
- [ ] Testes integrados de corrupção, colisão, interrupção e recuperação.

### Gate B — UX e operação desktop

- [x] Modos Performance e Showcase.
- [x] Dashboard de simulação e séries RPM/LOAD independentes.
- [x] Gestão simulada do Scheduler na GUI.
- [ ] Aceitação interativa real dos 14 casos em Windows.
- [ ] Testes de operação prolongada e revisão de erros de UI em ambiente de utilizador.

### Gate C — Instalação e distribuição

- [x] Installer smoke em Windows CI.
- [x] Construção PyInstaller onedir e startup smoke.
- [x] Metadados EXE, ZIP, manifesto e SHA-256 verificados no CI.
- [ ] Dependências reproduzíveis com lockfile/política de actualização.
- [ ] Instalação e extracção manual em Windows real, incluindo caminhos com espaços.
- [ ] Relatório manual 14/14 PASS.
- [ ] Revisão humana e aprovação explícita antes de qualquer publicação.

### Gate D — Limites e segurança

- [x] Produto documentado como gestão/simulação local.
- [x] Sem caminho observado de escrita física ou flash ECU.
- [ ] Auditoria final de dependências e processo de actualização documentados.
- [ ] Qualquer futura integração ECU requer arquitectura isolada, autorização explícita, fail-closed, bancada identificada e plano de validação próprio. Não faz parte da prontidão da versão simulada.

## 10. Prioridades de execução

1. **Infraestrutura CI:** disponibilizar o workflow da #42 na cadeia #39/#40/#41 e obter CI Windows no SHA exacto da #41.
2. **Integração de dados:** consolidar #30, #39, #40 e #41 numa sequência de branches revisável; validar ownership e recuperação.
3. **Mapas e perfis:** reconciliar #28/#32/#33/#35 com #41; unificar schema e completar round-trip.
4. **Documentação e dependências:** manter roadmap alinhado com main e PRs; avaliar lockfile e auditoria de dependências da #25.
5. **Aceitação Windows:** executar os 14 casos numa máquina real e guardar evidência verificável.
6. **Release:** só depois dos gates A–D aplicáveis, revisão humana e aprovação explícita.

## 11. Regras de governação

- Não confundir branch CI verde com código integrado.
- Não somar testes de PRs empilhadas como se fossem uma execução única.
- Não confundir smoke test do instalador com instalação aceite em máquina real.
- Não marcar testes manuais PASS por inferência ou por CI sintético.
- Não publicar tag ou GitHub Release sem aprovação explícita.
- Não alterar protecções, permissões, credenciais ou configurações sensíveis sem autorização.
- Não apagar branches nem reescrever histórico como parte da reconciliação.
- Não ligar ECU nem executar escrita física, flash ou programação de hardware.

---

**Conclusão desta auditoria:** a main continua estável no SHA indicado e contém os marcos integrados até à GUI simulada do Scheduler. O desenvolvimento posterior de persistência, mapas, validação numérica e infraestrutura CI está distribuído por PRs abertas. A versão 0.1.0 ainda não está pronta para release: faltam integração, validação ponta a ponta e aceitação manual real 14/14.


## 12. Actualização de auditoria — 11-12-2026

Esta secção actualiza o snapshot GitHub de 08-12 sem reescrever a evidência histórica acima. A classificação de prontidão do produto mantém-se: **protótipo desktop de gestão/simulação; 0.1.0 não pronta para release**.

### Estado do repositório confirmado em 11-12-2026

| Indicador | Estado observado |
|---|---:|
| `main` SHA | `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee` (inalterada) |
| Pull Requests abertas | 17 |
| Branches devolvidas na primeira página | 47; inventário total não confirmado |
| Issues independentes abertas | 0 |
| GitHub Releases | 0 |

### Reprodutibilidade e segurança — PRs empilhadas

- **#44 — dependências Windows:** Draft/open, base `main`, head `c383d99e8c3db4f6b9951728be443f39f5caa8c7`. Windows CI #274 SUCCESS: 80 testes PASS, 14 warnings, instalador, PyInstaller 6.22.3, EXE, ZIP e SHA-256 verificados.
- **#45 — auditoria do ambiente fixado:** Draft/open, base na branch da #44, head `ed398b11b7d8b17e0f9fa1eadf5daf58c2ef4c7e`. Security Audit #3 SUCCESS: instala toolchain + runtime + dev/test + build no ambiente isolado, `pip check` PASS e pip-audit reportou `No known vulnerabilities found`. Windows CI #277 SUCCESS no mesmo SHA: 80 testes PASS, 14 warnings, instalador, build, arranque e ZIP verificados.
- A #45 transporta as melhorias relevantes anteriormente propostas em #25 e #42: Dependabot semanal, upgrades das Actions, auditoria alargada e cobertura de push em branches `fix/**`, `test/**`, `chore/**`, `docs/**`, além de pull requests sem filtro restritivo de branch base.
- **#25 e #42 foram encerradas como superseded pela #45.** Os respectivos branches foram preservados; não houve merge.
- A auditoria da #45 é uma verificação temporal do ambiente Python instalado e das dependências transitivas consultadas. Não cobre runner/OS, DLLs nativas, código-fonte ou firmware. O scanner e as suas dependências também são instalados no ambiente isolado de auditoria e entram no inventário auditado.
- Os ficheiros de constraints continuam sem hashes de wheels/sdists. A versão pinada não é ainda um lock criptograficamente verificado.

### Impacto no roadmap

- A infraestrutura de CI e segurança proposta está validada em branches empilhadas, mas **não está integrada em `main`**.
- A configuração de CI actualmente integrada em `main` permanece a versão antiga até uma integração aprovada.
- Os 14 casos de aceitação Windows manual real continuam pendentes; CI sintético não equivale a aceitação 14/14.
- A consolidação ponta a ponta de perfis, mapas e backups continua prioritária e por integrar.
- Nenhuma release foi publicada. A versão 0.1.0 continua bloqueada pelos gates de integração, persistência/mapas, aceitação manual e aprovação final.

**Governação:** sem merge, sem alteração da main, sem eliminação de branches, sem release e sem operações ECU/hardware nesta actualização.


## 13. Actualização de auditoria — 11-12-2026, 18:17 UTC

Esta secção regista a reconciliação das PRs de mapas e perfis realizada depois do snapshot da secção 12. Não reescreve o histórico anterior.

### Estado GitHub confirmado

| Indicador | Estado |
|---|---:|
| `main` SHA | `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee` (inalterada) |
| Pull Requests abertas | 16 |
| PRs encerradas nesta reconciliação | #33 (superseded, sem merge) |
| Branch da #33 | Preservada |
| PRs #39/#40/#41 | Draft/open, sem merge |
| PRs #28/#30/#32/#35 | Open, sem merge |

### Reconciliação do contrato perfil → mapa

A PR #33 foi comparada directamente com #35 e #41. A sua implementação inicial procurava qualquer campo string terminado em `.json` e exigia exactamente uma correspondência. Esse contrato foi substituído por uma regra mais restrita:

- Apenas o campo explícito `map` é autoritativo.
- Strings JSON não relacionadas são ignoradas.
- Mapas com várias tabelas numéricas não são seleccionados arbitrariamente pela GUI.
- Referências explícitas inválidas não fazem fallback para arrays numéricos embutidos.
- Perfis legacy sem `map` mantêm compatibilidade com arrays numéricos inline.
- A resolução respeita a origem do perfil (template ou perfil do utilizador).

A cadeia #35 → #41 contém a integração no editor e os testes correspondentes. A PR #33 foi encerrada em 11-12-2026 como superseded, com comentário de rastreabilidade; a branch `fix-explicit-profile-map-resolution-20261130` foi preservada. Não houve merge nem eliminação de histórico.

### Evidência de CI por SHA

- PR #28: Windows CI pull_request run `46344861385`, SUCCESS no head `099d62cdc6abf67551886c2e893798ebc9b70339`.
- PR #30: Windows CI pull_request run `46343737467`, SUCCESS no head `f9f522ed3f183482a82fbbb31b58e3f72930a9eb`.
- PR #32: Windows CI push run `46356386958`, SUCCESS no head `4d4480b7383e138765a51615df2fccc0b80912ab`; uma execução posterior foi cancelada.
- PR #35: Windows CI push run `46763920143`, SUCCESS no head `6a2eb53f3dc9e7a4acd7c112481962ebdc98d04a`.
- PR #39: Windows CI pull_request run `47288032557`, SUCCESS no head `5e4733932d2f47f164c1ccacf41cacf3a0979f7e`; a execução push observada foi cancelada.
- PR #40: Windows CI push run `47517371846`, SUCCESS no head `f4559d8fe1f1c17a4cf09c1ca9ab23c10939df49`.
- PR #41: o head original `62448326ce6ae3de84a627a53699bdd46c92915e` não tem execução directa. A validação foi feita num head derivado `6972f9444c5e850cadfa2a7ec27adbbfb40ed6bb`, contendo a alteração funcional da #41 e apenas o workflow Windows CI com triggers de branches de manutenção. Windows push run `48005816621`: SUCCESS, 115 testes PASS, 14 warnings. Isto valida o código funcional nesse head derivado; não cria um check no SHA original da PR #41.

Estes resultados pertencem a execuções e SHAs diferentes; não devem ser somados como uma única suite integrada. As PRs continuam por integrar.

### Próximas prioridades

1. Consolidar #39 → #40 → #41 e validar a cadeia de persistência/restore sem sobrescrita, mantendo ownership de templates e perfis do utilizador.
2. Consolidar #28 → #32 → #35 com #41 e testar o round-trip perfil → mapa → editor → perfil, incluindo mapas multi-tabela e referências inválidas.
3. Reconciliar a escrita atómica de perfis da #30 com a cadeia de restore antes de qualquer integração.
4. Avançar para hashes de artefactos das dependências apenas depois de provar a compatibilidade Windows CPython 3.11 e a instalação com `--require-hashes`.
5. Manter pendentes os 14 testes manuais reais Windows.

**Conclusão:** a #33 já não é uma implementação concorrente aberta; a cadeia #35/#41 define o contrato actual. A main continua inalterada e a versão 0.1.0 não está pronta para release. Sem merge, sem release e sem operações ECU/hardware.


## 14. Reconciliação GitHub — 14-12-2026, 11:35 UTC

Esta secção substitui qualquer snapshot anterior para o estado actual do repositório. As secções anteriores são histórico datado, não o estado de hoje.

### Estado integrado e inventário

- Repositório: `AndreVazao/ecu-pro-tune`, público; default branch `main`.
- Main: `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`, commit `docs: mark scheduler GUI readiness milestone`, datado de 26-11-2026. Não foi alterada nesta reconciliação.
- Pull Requests abertas: **16** — #24, #26, #28, #29, #30, #32, #35, #36, #37, #38, #39, #40, #41, #43, #44 e #45. Todas permanecem unmerged.
- Issues independentes abertas: **0** (pesquisa GitHub filtrada por `is:issue is:open`).
- GitHub Releases: **0** (endpoint de releases devolveu lista vazia).
- Aceitação manual Windows no PC do utilizador: **PENDENTE**. Os testes sintéticos do CI não são aceitação manual. Não há autorização para ECU física, flashing ou escrita de calibração.

### PRs abertas — estado por head exacto

| PR | Base | Head SHA | Estado | CI no head exacto | Mergeable |
|---:|---|---|---|---|---|
| #24 | main | `0a6d1bdb03576ecb9d37e4df93bf704ca99a13df` | open, ready | Windows CI PR run 45933409524 SUCCESS | true |
| #26 | main | `7af70f6930c3eef55d3ad23a59c6166502cf62f7` | open, draft | Windows CI PR run 45952955478 SUCCESS | true |
| #28 | main | `099d62cdc6abf67551886c2e893798ebc9b70339` | open, draft | Windows CI PR run 46344861385 SUCCESS | true |
| #29 | main | `5a26c0890796d8ff1e8ed91cdad60a41a68e163a` | open, draft | Windows CI PR run 46344281152 SUCCESS | true |
| #30 | main | `f9f522ed3f183482a82fbbb31b58e3f72930a9eb` | open, ready | Windows CI PR run 46343737467 SUCCESS | true |
| #32 | #28 branch | `4d4480b7383e138765a51615df2fccc0b80912ab` | open, draft | Windows CI push run 46356386958 SUCCESS; later run 46710475737 cancelled | true |
| #35 | #32 branch | `6a2eb53f3dc9e7a4acd7c112481962ebdc98d04a` | open, draft | Windows CI push run 46763920143 SUCCESS | true |
| #36 | main | `d63702b8cf062ae639dcaaa9d2d31b0019fd7f49` | open, ready | Windows CI PR run 46798562851 SUCCESS | true |
| #37 | main | `54a8c4d4f722afe0326986812189392d4ee5bc47` | open, draft | No workflow run found for this exact head | true |
| #38 | main | `dbc0a234f456715fb3d5f0bb5cbd28db4615e8c3` | open, ready | Windows CI PR run 47258383462 SUCCESS | true |
| #39 | main | `5e4733932d2f47f164c1ccacf41cacf3a0979f7e` | open, draft | Windows CI PR run 47288032557 SUCCESS; push run 47513394783 cancelled | true |
| #40 | #39 branch | `f4559d8fe1f1c17a4cf09c1ca9ab23c10939df49` | open, draft | Windows CI push run 47517371846 SUCCESS | true |
| #41 | #40 branch | `62448326ce6ae3de84a627a53699bdd46c92915e` | open, draft | No workflow run found for this exact head; a derived SHA is not equivalent | true |
| #43 | main | `7d55fe83c7241af3dbb409217a46082720dbe2e7` | open, draft | Windows CI PR run 48845676395 SUCCESS | true |
| #44 | main | `c383d99e8c3db4f6b9951728be443f39f5caa8c7` | open, draft | Windows CI PR run 48491101125 SUCCESS | true |
| #45 | #44 branch | `ed398b11b7d8b17e0f9fa1eadf5daf58c2ef4c7e` | open, draft | Windows CI PR run 48766987685 SUCCESS; Dependency Audit run 48766987673 SUCCESS | true |

`mergeable=true` é o valor reportado pela API no momento da consulta. Para cada head, a comparação com a main encontrou `ahead` e `behind=0`; isto é uma fotografia de ausência de divergência em relação à main, não substitui a revisão de cada stack nem garante que um PR empilhado possa ser integrado fora de ordem. Nos PRs stacked, a base correcta é a branch indicada na tabela.

### Lote 1 — revisão de prontidão (sem merge)

- **#24 — PRONTA TECNICAMENTE, sujeita à decisão do André.** CI Windows verde no head exacto; base main sem behind; diff limitado a documentação/testes do plano de aceitação e explicita Scheduler apenas simulado. Actualiza a aceitação de 14 para 15 casos; o caso novo continua por executar no Windows real.
- **#30 — PRONTA TECNICAMENTE, sujeita à decisão do André.** CI Windows verde no head exacto; gravação de perfil JSON usa temporário exclusivo no mesmo directório, flush/fsync, fecha antes de replace e limpa temporário em falha. Testes cobrem substituição, falha fsync e nomes temporários distintos. Sem migração de dados ou operação ECU.
- **#36 — PRONTA TECNICAMENTE, sujeita à decisão do André.** CI Windows verde no head exacto; rejeita NaN/±Infinity, booleanos e inteiros demasiado grandes no editor/validador; testes de regressão incluídos. Não escreve ECU.
- **#38 — PRONTA TECNICAMENTE, sujeita à decisão do André.** CI Windows verde no head exacto; acrescenta teste de regressão que verifica desenho de séries RPM e LOAD independentes. Não altera aquisição de dados nem introduz telemetria real.

Em todos os quatro, a API reporta mergeable=true, base main e comparação sem commits da main em falta. Não foram encontrados CI failures nos heads exactos. Esta classificação é revisão técnica preliminar; o André mantém a decisão de merge. Nenhum merge foi executado.

### Cadeias e ordem de integração proposta

1. **Lote 1 independente, ordem proposta #24 → #30 → #36 → #38.** Todos apontam directamente para main. Após cada merge, revalidar o PR seguinte contra a main actualizada e executar CI no novo contexto; não presumir que os checks anteriores cobrem a nova base.
2. **Mapas: #28 → #32 → #35.** Só depois de validar o lote base e rever o round-trip guardar → listar → carregar → associar perfil → editar. #41 tem dependência cruzada com a cadeia rollback (#39 → #40 → #41); resolver a integração conjunta antes de integrar #35/#41.
3. **Rollback/persistência: #39 → #40 → #41.** Bloqueado por prova de ownership template/utilizador, prevenção de sobrescrita, backup/restauro e identidade explícita do mapa; #41 não tem CI no seu head exacto.
4. **Dependentes independentes de produto: #26 e #29.** Integrar após revisão própria e CI na base actualizada; ambos têm CI verde nos heads consultados.
5. **Auditoria documental: #43.** Pode ser integrada depois de actualizar este snapshot e validar o novo head; não deve preceder o código que documenta.
6. **Build/segurança: #44 → #45.** #45 depende de #44; manter constraints sem hashes identificadas como limitação até provar instalação Windows CPython 3.11 com `--require-hashes`.

### Correcção de proveniência dos relatórios

- A consulta ao GitHub confirma a main em `574813fb3ad8f90ad5f34af0a7fd2967c2c8d4ee`; a mensagem é `docs: mark scheduler GUI readiness milestone`.
- A pesquisa de commits no repositório ECU ProTune por `3c3f` não devolveu resultados. Não há evidência GitHub que permita atribuir `3c3f…` a este repositório, a outra branch ou a outro repositório. A origem fica **não identificada**; os relatórios que o apresentaram como main deste produto estavam errados/não verificados.
- As contagens de testes 92→97 também não foram acompanhadas de run IDs, head SHAs ou logs que as liguem aos 16 PRs actuais. Não podem ser tratadas como resultados deste repositório. Só publicar contagens quando forem lidas dos logs de um workflow concluído, associado ao SHA completo indicado.
- Regra de reporte daqui em diante: inventário via API GitHub no momento da missão; cada CI citado com run ID, evento, conclusão e head SHA exacto; distinguir PR event de push; nunca transferir resultados de SHA derivado para o head original; não inferir merges; registar "não encontrado/não verificado" quando a API não devolver evidência.

**Conclusão:** 16 PRs abertas, zero issues independentes, zero releases, main inalterada, lote 1 tecnicamente pronto para decisão humana. #37 e #41 não têm CI no head exacto. A aceitação manual Windows continua pendente e bloqueia a prontidão final 0.1.0. Sem merges, sem releases, sem alteração de hardware ou ECU.
