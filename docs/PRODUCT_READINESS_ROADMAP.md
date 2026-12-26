# ECU ProTune — roadmap de prontidão do produto

**Estado actualizado:** 26-12-2026 (UTC)  
**Repositório:** [AndreVazao/ecu-pro-tune](https://github.com/AndreVazao/ecu-pro-tune)  
**Branch principal:** `main`  
**Baseline funcional:** lotes 1, 2 e 3 integrados  
**Versão declarada:** 0.1.0

> Este documento descreve o estado integrado do produto. CI verde confirma os testes e os passos automatizados indicados, mas não substitui a aceitação manual no Windows do André. O produto permanece exclusivamente local e simulado.

## 1. Estado global

**Classificação:** aplicação desktop funcional para gestão, edição e simulação local; ainda não aceite para release final.

| Área | Estado actual | Evidência / limite |
|---|---|---|
| GUI desktop | Integrada | Tk/ttkbootstrap; construção e smoke tests Windows CI. |
| Modos Performance / Showcase | Integrados | Modos locais da aplicação. |
| Dashboard | Simulação local | RPM e LOAD em séries independentes; sem telemetria ECU real. |
| Perfis | Integrados | Templates separados de perfis do utilizador; validação local e gravação atómica. |
| Mapas | Integrados | Guardar, listar, carregar e biblioteca local; editor ligado aos mapas. |
| Referência perfil → mapa | Integrada | Campo explícito `map` é autoritativo; referências inválidas não fazem fallback silencioso; perfis legacy sem referência mantêm compatibilidade. |
| Backup / restauro | Integrados | Ownership de perfis do utilizador; UI com pré-visualização e confirmação; templates distribuídos protegidos. |
| Scheduler | Core e GUI simulada | Gestão local de agendamentos e recuperação de callbacks transitórios; nenhuma acção física. |
| Sugestões Stage 1/2/3 | **Parcial** | Núcleo de propostas abstractas de simulação integrado em 25-12-2026; falta UI, limites de engenharia específicos por veículo e aceitação manual. Não representa calibração física. |
| Validação numérica | Integrada | Rejeição de valores não finitos e entradas inválidas nos fluxos abrangidos pelos testes. |
| Persistência | Integrada nos fluxos abrangidos | Escrita atómica de perfis e publicação segura de backups; auditoria Windows de migração documentada, sem migração automática para LocalAppData activada. |
| Dependências Windows | Versões fixadas | Runtime, testes, build e toolchain com constraints para Windows CPython 3.11; hashes de wheels/sdists ainda não incluídos. |
| Auditoria de dependências | **Com exceção temporária** | O workflow continua activo, mas exclui explicitamente `CVE-2026-137940` via `ignore-vulns`; Pillow 13.0.0 permanece no lock Windows. Resultado verde não significa ausência de vulnerabilidades. Issue [#58](https://github.com/AndreVazao/ecu-pro-tune/issues/58). |
| Build Windows | CI validado | Instalador smoke, PyInstaller onedir, metadados EXE, arranque, ZIP, manifesto e verificação independente. |
| Aceitação manual Windows | **PENDENTE** | 15 casos por executar no Windows físico do André. |
| Release 0.1.0 | **BLOQUEADA** | Não publicar até existir aceitação manual real 15/15 e aprovação final explícita. |
| Hardware ECU | FORA DO ÂMBITO | Sem comunicação física, escrita de calibração, flashing ou programação de hardware. |

## 2. Lotes integrados

Os lotes de implementação 1, 2 e 3 estão integrados na `main`. As secções abaixo descrevem o resultado consolidado, não branches pendentes.

### Lote 1 — integridade e protecção dos dados

- Gravação atómica de perfis: temporário exclusivo no mesmo directório, UTF-8, flush/fsync, fecho antes de replace e limpeza em falha.
- Protecção contra valores NaN, infinitos e valores numéricos fora da representação suportada.
- Teste de regressão dos gráficos RPM e LOAD como séries independentes.
- Plano, recorder, validator e harness PowerShell de aceitação Windows com 15 casos.
- Regressões detectadas na integração seguinte foram recuperadas e verificadas contra a baseline histórica do lote 1.

### Lote 2 — scheduler e validação de perfis

- Scheduler recupera de falhas transitórias de callbacks sem perder a capacidade de continuar.
- Validação de perfis é local; não aplica configurações a uma ECU.
- Mensagens de log identificam a origem e o contexto dos erros.
- A semântica de templates e perfis do utilizador mantém-se separada.

### Lote 3 — mapas, biblioteca, restauro e referências explícitas

- Gestão local de mapas: guardar, listar e carregar.
- Biblioteca de mapas integrada com o editor.
- Integração do editor com os mapas e os perfis.
- Referência explícita perfil → mapa; o mapa declarado prevalece sobre arrays numéricos embutidos.
- Referências explícitas inválidas não provocam fallback silencioso; perfis legacy sem referência continuam suportados.
- Ownership dos backups limitado a perfis do utilizador, sem substituir templates distribuídos.
- Interface de restauro com pré-visualização do destino e confirmação explícita antes de criar/substituir perfis.
- Substituição e publicação protegidas por operações atómicas; limpeza de temporários limitada ao padrão e à janela de segurança definidos.

### Infraestrutura e segurança integradas

- Dependências runtime, de testes, build e bootstrap com versões fixadas para Windows CPython 3.11.
- Instalador, launcher de testes, build local e Windows CI usam os ficheiros de constraints correspondentes.
- Dependabot semanal e auditoria de vulnerabilidades do ambiente Python instalado.
- A auditoria é temporal e limitada ao ambiente de pacotes Python; não cobre o sistema operativo, runner, DLLs nativas, código-fonte ou firmware.
- Os constraints ainda não têm hashes de wheels/sdists. A instalação com `--require-hashes` fica para uma melhoria futura, após gerar e validar hashes dos artefactos suportados.

## 3. Evidência de validação automatizada

### Baseline histórica (14-12-2026)

A baseline histórica integrada antes das alterações posteriores era:

- **Main:** `9479aa98888d92db1b4d61122a622b6f94e0c9f1`
- **Windows CI push:** [run 49402893783](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/49402893783)
- **Resultado:** 187 testes aprovados, 14 warnings.
- **Security Audit push:** [run 49402893877](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/49402893877)
- **Resultado da auditoria:** `No known vulnerabilities found`.

A sequência de integração preservou a contagem de testes: 167 → 168 → 169 → 180 → 185 → 185 → 187. A contagem final foi lida do log do workflow concluído, não inferida a partir de PRs ou de testes locais.

A CI também executou compilação Python, validação PowerShell, instalador Windows, imports, construção Tk, PyInstaller, verificação de metadados do EXE, smoke test de arranque, empacotamento e verificação independente do ZIP. Estes passos são automatizados e não contam como aceitação manual.

### Estado actual da integração (26-12-2026)

- **Main:** `00610317634db5b0342d1f293922419fff147480` (merge da PR [#69](https://github.com/AndreVazao/ecu-pro-tune/pull/69)).
- **Windows CI push:** [run 51809801615](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/51809801615) — `success`.
- **Dependency Audit push:** [run 51809801397](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/51809801397) — `success`, com a exclusão temporária de `CVE-2026-137940` ainda activa.
- A PR #69 integrou o núcleo de sugestões Stage em modo de simulação. O requisito continua parcial; não existe UI nem calibração física validada.
- O lock `requirements-win-py311.lock` mantém `Pillow==13.0.0`. A excepção está documentada em `docs/security/PILLOW_CVE_2026_137940_EXCEPTION.md`; não é uma correcção.
- O roadmap não declara uma contagem de testes actual sem consultar o log detalhado do run correspondente.

## 4. Aceitação manual Windows — gate obrigatório

O plano oficial está em `docs/ACCEPTANCE_TEST_WINDOWS.md` e contém **15 casos**.

**Estado actual: 0/15 confirmados como aceitação manual real nesta documentação; os 15 casos permanecem pendentes de execução no Windows físico do André.**

A aceitação deve ser executada na máquina Windows de utilizador, com evidência real registada e validada. O harness PowerShell e os relatórios sintéticos do CI apenas verificam o mecanismo de registo; não provam que os fluxos GUI foram executados pelo utilizador.

O gate inclui, entre outros aspectos:

- Instalação, arranque e compatibilidade do ambiente Python.
- Dashboard, navegação e operação interactiva.
- Perfis, mapas, associação explícita e editor.
- Backup, pré-visualização e restauro sem sobrescrever templates.
- Scheduler em simulação e confirmação de ausência de operações físicas.
- Build, extracção do pacote em caminho com espaços e integridade do arquivo.

**Nenhum caso pode ser marcado PASS por inferência, por CI sintético ou por resultado de uma branch.**

## 5. Critérios de prontidão 0.1.0

### Gate A — dados e funcionalidades locais

- [x] Gravação atómica de perfis.
- [x] Validação de entradas numéricas e JSON nos fluxos cobertos.
- [x] Biblioteca de mapas, editor e associação explícita perfil → mapa.
- [x] Ownership de backups e restauro seguro de perfis do utilizador.
- [x] Scheduler simulado com recuperação de callbacks.
- [ ] Executar e rever a aceitação manual real dos fluxos integrados em Windows.

### Gate B — operação desktop

- [x] GUI e modos Performance / Showcase.
- [x] Dashboard simulado com RPM e LOAD independentes.
- [x] Perfis, mapas, biblioteca, editor e restauro integrados.
- [x] Scheduler disponível apenas para gestão/simulação local.
- [ ] Aceitação interactiva real dos 15 casos no Windows físico.

### Gate C — instalação e distribuição

- [x] Windows CI com dependências fixadas por versão.
- [x] Installer smoke, PyInstaller, metadados EXE, startup smoke e verificação do ZIP.
- [x] Manifesto e SHA-256 do pacote verificados no CI.
- [ ] Instalar, extrair e operar a aplicação no Windows físico do André.
- [ ] Relatório manual real 15/15 PASS, validado e revisto.
- [ ] Aprovação final explícita antes de qualquer publicação.

### Gate D — segurança e limites

- [x] Aplicação limitada a gestão, visualização e simulação local.
- [x] Sem caminho de escrita física, flashing ou programação de ECU.
- [x] Auditoria do ambiente de dependências Python integrada.
- [ ] Melhoria futura: hashes de wheels/sdists e instalação verificável com `--require-hashes`. Esta melhoria não altera o estado dos gates manuais nem substitui a aceitação Windows.

## 6.1. Reconciliação de dependências — integrada em 17-12-2026

- [x] Verificador fail-fast `scripts/check_dependency_reconciliation.py` integrado na `main`.
- [x] Compara requisitos directos runtime/test/build com locks Windows CPython 3.11; segue includes e constraints, valida markers e rejeita pins ausentes, incompatíveis ou conflituosos.
- [x] Executado antes da instalação completa em Windows CI e Dependency Audit.
- [x] Evidência no commit `cc3f453caad0d6c0b79ee11c6c96744afe4d5116`: Windows CI push run [49981491176](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/49981491176) — SUCCESS; Security Audit push run [49981491184](https://github.com/AndreVazao/ecu-pro-tune/actions/runs/49981491184) — SUCCESS.
- [ ] Hashes de wheels/sdists e instalação com `--require-hashes` continuam por implementar; não inferir esta capacidade a partir da reconciliação de versões.

## 6. Próximas prioridades

1. **Aceitação manual Windows:** executar os 15 casos no PC físico do André, registar resultados reais e corrigir eventuais defeitos encontrados.
2. **Revisão do relatório:** validar que o relatório corresponde à versão exacta testada e que todos os 15 casos têm evidência.
3. **Melhoria futura da cadeia de dependências:** gerar hashes de artefactos para Windows CPython 3.11, validar instalação limpa com `--require-hashes` e documentar o processo de actualização.
4. **Release 0.1.0:** só depois de aceitação real 15/15 PASS e aprovação explícita do André. Até lá, não publicar tag nem GitHub Release.

## 7. Governação e segurança operacional

- GitHub e os commits/Actions são a fonte de verdade para integração e CI.
- Distinguir sempre testes de PR, push na main e aceitação manual.
- Não afirmar aceitação concluída sem relatório real dos 15 casos.
- Não publicar releases nem tags sem aprovação explícita.
- Não apagar branches nem reescrever histórico como rotina de integração.
- Não activar migração de dados ou alterar caminhos de persistência sem plano e validação próprios.
- Não ligar hardware, comunicar com ECU, escrever calibrações, executar flash ou programar dispositivos físicos.

---

**Conclusão (26-12-2026):** os lotes 1, 2 e 3 e as melhorias de Scheduler/JSON estão integrados; o núcleo de sugestões Stage também foi integrado, mas permanece parcial e estritamente simulado. Os runs actuais de Windows CI e Dependency Audit na main terminaram `success`; a auditoria mantém, porém, a exclusão temporária de `CVE-2026-137940` e não deve ser descrita como livre de vulnerabilidades. O estado da protecção da branch não foi confirmado nesta revisão: a leitura do endpoint de branch protection não está autorizada à integração e o endpoint de rulesets devolveu lista vazia. A issue [#68](https://github.com/AndreVazao/ecu-pro-tune/issues/68) continua a acompanhar a governação. O ECU ProTune continua um produto local de gestão e simulação, sem validação em hardware real. A versão 0.1.0 **não está pronta para release**: a aceitação manual real de 15/15 casos no Windows do André continua pendente e bloqueia qualquer publicação.
