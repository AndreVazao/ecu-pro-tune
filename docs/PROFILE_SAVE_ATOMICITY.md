# Integridade de gravação de perfis

## Âmbito

Este documento descreve o endurecimento de `ProfileManager.save_profile()`. A operação guarda um perfil JSON local; não aplica calibrações nem comunica com qualquer ECU.

## Comportamento exigido

- Validar o objeto e serializar JSON antes de criar ficheiros temporários.
- Criar o temporário de forma exclusiva e com nome único no mesmo directório do destino.
- Escrever em UTF-8, fazer `flush` e `fsync`, e fechar o ficheiro antes da substituição (compatibilidade Windows).
- Substituir o destino com uma operação atómica no mesmo sistema de ficheiros.
- Remover o temporário quando a escrita, sincronização ou substituição falhar.
- Preservar o perfil anterior quando a preparação da nova versão falhar.
- Manter a semântica existente: guardar novamente o mesmo nome substitui intencionalmente o perfil anterior.

## Evidência automatizada

A suite dedicada cobre:
- substituição de um perfil existente sem resíduos temporários;
- falha simulada de `fsync`, preservação do conteúdo anterior e limpeza;
- caminhos temporários distintos em gravações sucessivas.

A execução de CI desta branch deve validar os testes Python, o instalador, a construção Tk e o empacotamento Windows. Estes resultados não equivalem a aceitação manual no PC do utilizador.

## Limites

- A persistência continua a usar o directório fornecido ao `ProfileManager` (por defeito `PROFILES_DIR`).
- Esta alteração não migra dados para `%LOCALAPPDATA%\ECUProTune`; essa decisão continua separada e sujeita a aprovação.
- Não altera mapas, firmware, comunicação, flashing ou hardware.
