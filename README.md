# ECU Pro Tune

Aplicação desktop Python para gestão visual de perfis de calibração automóvel, edição de mapas, visualização de curvas, backups, rollback e apresentação operacional.

## Estado atual

- Versão atual: 0.1.0.
- GUI ttkbootstrap funcional.
- Modos Performance e Showcase.
- Dashboard com telemetria simulada.
- Gestor de perfis e mapas.
- Editor de mapa numérico com validação e gravação local de mapas sem sobrescrever ficheiros existentes.
- Gráfico live com matplotlib.
- Backup de perfis e rollback.
- Scheduler com persistência validada, gestão GUI para listar/criar/cancelar e callback exclusivamente simulado.
- Testes automatizados e Windows CI.
- Ambiente virtual isolado.
- Nenhuma escrita física de ECU nesta fase.

## Instalação Windows

Requisito validado: **Python 3.11**, instalado com o Python Launcher (py).

1. Executa install_ecu_pro_tune.bat.
2. O instalador cria ou valida .venv, instala as dependências e executa pip check.
3. FFmpeg é opcional. O instalador não o instala sem confirmação; a GUI e os sons WAV de fallback funcionam sem FFmpeg.

Arranque:

    .venv\Scripts\python.exe -m src.app.main

Guia detalhado: docs/WINDOWS_INSTALL.md.

## Testes

Executa ecu_test.bat.

Ou diretamente:

    .venv\Scripts\python.exe -m pytest -q tests

## Build Windows

Executa build_exe.bat. O build inclui os diretórios configs e maps, além dos recursos de ttkbootstrap e matplotlib.

O build cria dist\ECUProTune\ECUProTune.exe e o pacote versionado em release\ECUProTune-Windows-Python311-v0.1.0.zip, acompanhado por BUILD-MANIFEST.json e SHA256SUMS.txt. O executável inclui metadados de versão Windows (0.1.0.0). O ZIP mantém a pasta completa, incluindo _internal.

## Documentação de release

- Histórico: CHANGELOG.md.
- Roadmap global e critérios de prontidão: docs/PRODUCT_READINESS_ROADMAP.md.
- Plano de aceitação manual no Windows: docs/ACCEPTANCE_TEST_WINDOWS.md.
- Registo estruturado dos 15 testes manuais: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\\record_windows_acceptance.ps1`.
- Validação do relatório e gate de aceitação: `scripts\\validate_windows_acceptance.ps1`.
- Teste de integração PowerShell no Windows CI: `tests\\test_windows_acceptance_validator.ps1`.
- Gate final de prontidão da release: `scripts\\check_release_readiness.ps1`.
- Empacotamento e integridade: docs/RELEASE_PACKAGING.md.
- Verificador independente do pacote: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts\\verify_release.ps1 -ReleaseDirectory release`.

## Arquitetura

- src/app: interface e dashboard
- src/core: serviços centrais
- src/tuning: mapas, validação e gráficos
- src/utils: paths e utilitários
- configs: perfis
- maps: mapas
- tests: testes
- docs: documentação

## Segurança

O software atual trabalha em modo de gestão/simulação. O botão Guardar mapa grava apenas um ficheiro JSON local validado e não comunica com a ECU. Não existe driver de escrita física nem rotina de flash. Qualquer futura integração de hardware deverá ser isolada, explicitamente validada e bloqueada por defeito.
