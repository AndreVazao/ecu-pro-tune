# ECU ProTune — Visão do produto e requisitos (documento-mestre)

> Criado a 24/12/2026 a pedido expresso do André, a partir do contexto real recuperado das duas primeiras conversas de desenvolvimento («ECU Repro Metade Ok», desde março/2025, e «ECU Pro Tune Continuação Ok», set–out/2025) e do estado verificado do repositório. Este documento é a fonte de verdade do que o programa tem de fazer. Qualquer agente (ChatGPT, Muse ou outro) que trabalhe neste projeto lê este documento primeiro, segue a ordem da secção 6 e só marca um requisito como feito com a prova definida na secção 7.

## 1. O que o André quer (visão original)
Uma **empresa de reprogramação ECU assistida por IA**, e o ECU ProTune é o programa que a suporta. Fluxo: 1) dados do carro/cliente; 2) diagnóstico; 3) a IA **sugere** mapas/alterações (Stage 1/2/3 e afins) com justificação; 4) **validação de segurança** (limites de boost, EGT, AFR e afins); 5) o André **decide e valida manualmente** — nada se aplica sem aprovação dele; 6) testa-se, regista-se, entrega-se, com histórico completo. Papéis fixos (março/2025): **a IA sugere, o humano decide e valida**. A IA também ajuda no cálculo de preços/orçamentos.

## 2. Regras invioláveis
- **Simulação apenas** até decisão expressa em contrário do André: nenhuma escrita em ECU real, nenhum flash, nenhum driver, nenhum hardware ligado pelo programa. Integração futura com hardware exige autorização expressa dele, arquitetura isolada, fail-closed, bancada identificada e validação própria.
- **Aprovação manual** do André antes de aplicar alterações; backup do original sempre, versões/histórico e restauro.
- **Segurança primeiro**: limites validados, valores fora de gama ou não finitos rejeitados com mensagem clara, dados corrompidos nunca aceites em silêncio.
- **Nunca inventar estado**: afirmações sobre o repositório exigem evidência verificável; continuar do estado real, sem repetir trabalho.
- **Nunca resolver conflitos substituindo ficheiros inteiros** por versões antigas; a contagem de testes nunca desce sem explicação teste a teste.
- Release, gasto, credenciais e passos no PC físico do André são decisões expressas dele.

## 3. Requisitos (estado atualizado 25/12/2026: ✅ feito e testado · 🟡 parcial · ⬜ por fazer)
### 3.1 Núcleo de calibração
- ✅ Perfis: criar, guardar (atómico), carregar, validar, referências explícitas a mapas sem fallback silencioso.
- ✅ Biblioteca local de mapas: guardar, listar, carregar com segurança.
- ✅ Editor numérico de mapas com validação de gama e rejeição de não finitos.
- ✅ Curvas de binário/potência e gráfico ao vivo.
- 🟡 Sugestões assistidas Stage 1/2/3: núcleo de simulação implementado em `src/tuning/stage_suggestions.py`, com alterações por ponto e justificação, validação individual/total no intervalo existente -100..100, rejeição de propostas excessivas/não finitas, revalidação da origem e aprovação explícita para criar perfil/mapa novos com backup do perfil original. Os deltas atuais são unidades abstratas de simulação, não calibração física de boost/AFR/ignição/RPM. Parcial: falta interface, dados/limites de engenharia específicos por veículo e aceitação manual do André.
- ⬜ Calculadora de engenharia: admissão, turbos híbridos, caudal/pressão (março/2025), fórmulas e limites documentados.
### 3.2 Dashboard e telemetria (simulados)
- ✅ Dashboard simulado: RPM, boost, carga, temperatura, lambda, manómetros, gráfico, ligar/desligar limpo, sem hardware.
- ✅ Alertas sonoros de limites.
- 🟡 Registo/exportação de logs (CSV) e relatórios PDF ligados à simulação.
- ⬜ Autenticação de utilizador — só se o André confirmar que a quer numa app desktop local.
### 3.3 Segurança de dados
- ✅ Backup/restauro com pré-visualização e confirmação; backups do utilizador separados dos modelos; publicação atómica.
- ✅ Agendador simulado com recuperação após falha.
- ✅ Agendador crash-safe (#57) e rejeição de chaves JSON duplicadas (#59), integrados na main.
- ⬜ Histórico de versões de perfis/mapas visível na interface, com restauro de qualquer versão.
### 3.4 Empresa: clientes, veículos, serviços, preços
- ⬜ Módulo clientes/veículos/serviços; ⬜ preços/orçamentos assistidos com regras do André (não inventar preços); ⬜ relatórios PDF para o cliente. Só avançam com campos/regras definidos pelo André, depois do núcleo aceite.
### 3.5 Plataforma e entrega
- ✅ Desktop Windows Python 3.11, instalador, executável com integridade verificável; dependências bloqueadas/coerentes; auditoria automática.
- 🟡 Hashes individuais de dependências; alerta Pillow (issue #58) a aguardar versão corrigida publicada.
- ⬜ Aceitação manual do André: 15 casos Windows real, 0/15 — portão da release 0.1.0; relatórios sintéticos nunca contam.
- ⬜ Release pública 0.1.0 só após aceitação e aprovação dele.

## 4. Peças à espera (25/12/2026)
#53, #55, #56, #57 e #59 foram integradas na main em 24/12/2026. #54 ttkbootstrap permanece aberta e incoerente, sem alterações nesta passagem. #47 Matplotlib, #48 NumPy e #49 Playsound permanecem abertas e adiadas até depois da aceitação manual. A exceção temporária Pillow continua documentada e acompanhada pela issue #58, aberta até ser publicada uma versão corrigida.

## 5. Como se trabalha
Conversa de desenvolvimento: a numerada corrente no Mecânica (hoje «ECU ProTune 7»); missão diária é só relatórios, nunca briefings para lá. Muse testa ponta a ponta antes de integrar; erros simples corrige, complexos vão para o ChatGPT. Merge autorizado quando verde e sem estragar; reportar ao André em linguagem simples.

## 6. Ordem de avanço
1. ✅ Integrar peças boas de #53–#59 (concluído em 24/12/2026; #54 continua separada). 2. Pillow quando houver correção publicada. 3. Aceitação manual 15 casos → release 0.1.0 se ele aprovar. 4. 🟡 Sugestões assistidas Stage em simulação: núcleo implementado; falta interface, limites de engenharia específicos por veículo e aceitação manual. 5. Calculadora de engenharia e exportação logs/relatórios. 6. Histórico de versões na interface. 7. Módulos de empresa com regras do André. 8. Hashes e atualizações adiadas reavaliadas após aceitação.

## 7. Definição de «feito» (prova ponta a ponta)
Um requisito só está feito quando: implementado na main; testes automáticos a cobri-lo e suite completa a passar sem descer; exercitado ponta a ponta na máquina do Muse como um utilizador; e, tocando interface Windows, com PASS real do André na aceitação manual. O programa está «exatamente como pedido» com todos os requisitos da secção 3 ✅ nesta prova e aceitação 15/15.
