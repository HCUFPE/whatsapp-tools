# Resposta e Orientações Atualizadas da Sede (Suporte Técnico)

> **Data do registro:** 26/11/2026  
> **Origem:** Contato com Suporte Técnico da Sede (Rafael) e comunicados atualizados do time técnico.

---

## 1. Resposta Direta — Suporte Técnico (Rafael)

- **Consultas SQL:** Existem **3 queries** disponíveis (cirurgia, consulta e exame), a serem enviadas na sequência.
- **POP e Gabarito CSV:** Ainda **não há POP** publicado. O próprio Módulo de Campanhas possui o modelo referente ao formato esperado para recepcionar o CSV.
- **Validação / Testes e Consentimento (Item 1):** É importante validar com um teste; o primeiro envio ao paciente é sempre a mensagem de consentimento.
- **Escopo Inicial vs. Segunda Etapa (Item 2):** Neste primeiro momento serão enviados apenas o **fluxo de consentimento** e a **confirmação de procedimentos** (consulta, exame e cirurgia). Cancelamentos e reagendamentos terão scripts criados em uma **segunda etapa**.
- **Nota Técnica, Campanha-Modelo e Nomenclatura (Item 3):**
  - A confirmação sobre a publicação da Nota Técnica deve ser verificada com **Clayr** e **André**.
  - Já existe uma **campanha-modelo criada para cada hospital**.
  - A cada nova execução, é necessário **clonar a campanha-modelo** e informar a data de execução.
  - Para a **nomenclatura**, manter o padrão da primeira campanha já criada.
- **Disponibilidade:** Rafael em atividades na HUAP no dia seguinte ao contato; disponível para dúvidas e apoio na quarta-feira.

---

## 2. Orientações Atualizadas — Incidente WABA e Configuração de Datas

- **Incidente resolvido (bloqueio da WABA na Meta):** Uma campanha criada com intervalo entre início e fim de apenas **5 minutos** não conseguiu iniciar antes do prazo de término, gerando um loop de tentativas de finalização sem sucesso que ocasionou o bloqueio da WABA junto à Meta.
- **Regra de intervalo mínimo:** Utilizar sempre um **intervalo de tempo superior a 6 horas** nas campanhas (foi solicitada à equipe técnica a implementação de uma trava no sistema para evitar falha humana).
- **Uso dos campos de data:** Não é necessário utilizar os campos de data na campanha, **a não ser que precisem programar a campanha para outro dia**.

---

## 3. Processo Operacional Atualizado (TI Local + Atendimento / Dialoga)

### Tarefa da TI Local
1. Extrair **separadamente** os dados das marcações de **consultas, exames e cirurgias** registradas no AGHU.
2. Gerar o arquivo CSV e disponibilizá-lo para a **Gestora do atendimento** providenciar a validação dos dados (ex.: orientações ao paciente).
3. **Somente após essa validação/ajustes**, realizar o disparo em massa aos pacientes.
4. **Escopo restrito nesta fase:** enviar apenas o fluxo de termo de consentimento e confirmação de procedimentos (consulta, exame e cirurgia). Cancelamentos e reagendamentos ficam para uma segunda etapa.
5. **Teste prévio:** Entrar em contato com a equipe de atendimento/negócio para realizar um **teste do fluxo** antes de iniciar os disparos diretamente aos pacientes. (Em caso de dúvidas da TI, acionar o suporte da Sede).

### Tarefa do Monitor / Agente no Dialoga
1. O paciente recebe automaticamente a primeira mensagem solicitando **consentimento** para receber informações do agendamento.
2. Se concordar, o fluxo envia automaticamente os dados do agendamento solicitando **confirmação da marcação**.
   - Se **confirmar**, o fluxo é encerrado automaticamente registrando a confirmação.
   - Se quiser **remarcar, cancelar etc.**, o paciente clica na opção de **falar com um atendente**, sendo direcionado à fila vinculada aos atendentes daquele tipo de atendimento no Dialoga.
3. Os monitores/agentes selecionam o paciente na fila, visualizam o histórico de mensagens já enviadas e dão continuidade ao atendimento.
4. **Atualização no AGHU:** Nesta fase do projeto, qualquer **cancelamento ou reagendamento** deverá ser realizado **de forma manual no sistema AGHU**.
