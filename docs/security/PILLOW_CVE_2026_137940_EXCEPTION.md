# Exceção temporária — Pillow CVE-2026-137940

**Estado:** exceção temporária aprovada pelo responsável do projeto em 24/12/2026.  
**Issue de acompanhamento:** [#58](https://github.com/AndreVazao/ecu-pro-tune/issues/58).  
**CVE abrangido:** `CVE-2026-137940` — e nenhum outro identificador.

## Motivo e evidência disponível

- O ambiente bloqueado inclui Pillow 13.0.0 como dependência transitiva.
- Na data desta decisão, a versão corrigida 13.1.0 ainda não foi publicada; a versão upstream mais recente confirmada é 13.0.0.
- A aplicação não importa `PIL` nem `PIL.ImageMath`. Foi acrescentado um teste automatizado que percorre o código da aplicação e falha perante qualquer importação do pacote `PIL`.
- A ausência de importações diretas reduz a superfície de utilização conhecida, mas não corrige o pacote, não prova ausência de risco e não elimina o advisory.

## Limites estritos da exceção

A auditoria continua a verificar todos os pacotes instalados. A única exclusão temporária permitida é `CVE-2026-137940`, através do input específico `ignore-vulns` do workflow de Dependency Audit.

Não são permitidos:
- outros CVEs ou advisories na lista de exclusão;
- desativar a auditoria, permitir falhas, ou reduzir o conjunto de pacotes auditados;
- ignorar avisos de outras dependências;
- alterar locks ou declarar o Pillow corrigido sem versão upstream corrigida.

## Revisão e remoção obrigatórias

Assim que Pillow 13.1.0 (ou versão posterior oficialmente corrigida) for publicada e houver wheel compatível com Windows / Python 3.11:

1. confirmar o advisory e a correção upstream;
2. atualizar o pin transitivo e reconciliar os locks numa PR própria;
3. executar Windows CI e Dependency Audit sem qualquer exclusão para este CVE;
4. remover `ignore-vulns` do workflow e eliminar este documento;
5. atualizar a issue #58 com a evidência e só então avaliar o seu encerramento.

A issue #58 permanece aberta enquanto a exceção existir. Esta decisão é uma aceitação temporária e documentada do finding, não uma correção da vulnerabilidade nem autorização para publicar a release 0.1.0.
