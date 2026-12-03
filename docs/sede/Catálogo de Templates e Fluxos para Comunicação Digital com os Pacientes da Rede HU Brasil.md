# Catálogo de Templates e Fluxos para Comunicação Digital com os Pacientes da Rede HU Brasil

- **Coordenação-Geral de Regulação**
- **Coordenação-Geral de Arquitetura de Sistemas**
- **Instituição:** HU Brasil — Hospitais Universitários Federais | SUS | Ministério da Educação | Governo do Brasil
- **Endereço (rodapé):** SCS Q.6 - Asa Sul, Brasília - DF · 70308-200 · (61) 3255-8900

---

## Templates aprovados e ativos

### T01 • Confirma o consentimento e o número do paciente

- **Nome:** `confirma_paciente_consentimento`
- **Objetivo:** Iniciar a comunicação, trazendo a logo do HUF; colher o consentimento ou não para receber mensagens e confirmar se aquele é o número correto do paciente. Pode ser utilizado para iniciar um fluxo de mensagem em massa ou para iniciar um atendimento individual dentro da ferramenta de atendimento.
- **Variáveis:**
  - `{{1}}` = Nome do HUF
  - `{{2}}` = Nome do paciente

**Template com variáveis:**

> Olá!
>
> O(a) `{{1}}` gostaria de enviar por este número informações e orientações sobre seus atendimentos. Se você é `{{2}}` ou seu responsável legal, concorda em receber as mensagens?
>
> Caso este número não pertença ao paciente ou responsável, selecione "Não sou eu".
>
> **Botões:** `Concordo` | `Não concordo` | `Não sou eu`

**Exemplo com variáveis preenchidas:**

> Olá!
>
> O(a) **Hospital Universitário da Universidade Federal do Maranhão** gostaria de enviar por este número informações e orientações sobre seus atendimentos. Se você é **João da Silva** ou seu responsável legal, concorda em receber as mensagens?
>
> Caso este número não pertença ao paciente ou responsável, selecione "Não sou eu".

---

### T02 • Confirma agendamento: consulta

- **Nome:** `confirma_consulta`
- **Objetivo:** Confirmar o agendamento de consulta.
- **Variáveis:**
  - `{{1}}` = Especialidade da consulta
  - `{{2}}` = Nome do HUF
  - `{{3}}` = Data
  - `{{4}}` = Hora
  - `{{5}}` = Endereço do HUF
  - `{{6}}` = Local dentro do HUF (unidade, prédio, andar, sala etc)
  - `{{7}}` = Orientações (preparo, documentos, acompanhante etc)

**Template com variáveis:**

> Sua consulta de `{{1}}` no(a) `{{2}}` está agendado para:
>
> - 📅 Data: `{{3}}`
> - ⏰ Hora: `{{4}}`
> - 📍 Endereço: `{{5}}`
> - 🏥 Local: `{{6}}`
>
> `{{7}}`
>
> Você confirma?
>
> **Botões:** `Confirmo` | `Falar com [HUF]` (ex.: `Falar com Huab-UFRN`)

**Exemplo com variáveis preenchidas:**

> Sua consulta de **Dermatologia** no(a) **Hospital Universitário da Universidade Federal** está agendado para:
>
> - 📅 Data: **13/10/2026**
> - ⏰ Hora: **15:00**
> - 📍 Endereço: Rua Barão de Itapary 227 - Centro
> - 🏥 Local: Unidade de Dermatologia, 3º andar, sala 302
>
> Levar identidade e chegar 30 minutos antes.
>
> Você confirma?

---

### T03 • Confirma agendamento: exame

- **Nome:** `confirma_exame`
- **Objetivo:** Confirmar o agendamento de exame.
- **Variáveis:**
  - `{{1}}` = Especialidade do exame
  - `{{2}}` = Nome do HUF
  - `{{3}}` = Data
  - `{{4}}` = Hora
  - `{{5}}` = Endereço do HUF
  - `{{6}}` = Local dentro do HUF (unidade, prédio, andar, sala etc)
  - `{{7}}` = Orientações (preparo, documentos, acompanhante etc)

**Template com variáveis:**

> Seu exame `{{1}}` no(a) `{{2}}` está agendado para:
>
> - 📅 Data: `{{3}}`
> - ⏰ Hora: `{{4}}`
> - 📍 Endereço: `{{5}}`
> - 🏥 Local: `{{6}}`
>
> `{{7}}`
>
> Você confirma?
>
> **Botões:** `Confirmo` | `Falar com [HUF]` (ex.: `Falar com HU-UFMA`)

**Exemplo com variáveis preenchidas:**

> Seu exame **Laboratorial** no(a) **Hospital Universitário da Universidade Federal do Maranhão** está agendado para:
>
> - 📅 Data: **13/10/2026**
> - ⏰ Hora: **16:00**
> - 📍 Endereço: Rua Barão de Itapary 227 - Centro
> - 🏥 Local: Laboratório
>
> Fazer 8 horas de jejum.
>
> Você confirma?

---

### T04 • Confirma agendamento: cirurgia

- **Nome:** `confirma_cirurgia`
- **Objetivo:** Confirmar o agendamento de cirurgia.
- **Variáveis:**
  - `{{1}}` = Especialidade da cirurgia
  - `{{2}}` = Nome do HUF
  - `{{3}}` = Data
  - `{{4}}` = Hora
  - `{{5}}` = Endereço do HUF
  - `{{6}}` = Local dentro do HUF (unidade, prédio, andar, sala etc)
  - `{{7}}` = Orientações (preparo, documentos, acompanhante etc)

**Template com variáveis:**

> Sua cirurgia `{{1}}` no(a) `{{2}}` está agendada para:
>
> - 📅 Data: `{{3}}`
> - ⏰ Hora: `{{4}}`
> - 📍 Endereço: `{{5}}`
> - 🏥 Local: `{{6}}`
>
> `{{7}}`
>
> Você confirma?
>
> **Botões:** `Confirmo` | `Falar com [HUF]` (ex.: `Falar com HU-UFMA`)

**Exemplo com variáveis preenchidas:**

> Sua cirurgia **Cardiovascular** no(a) **Hospital Universitário da Universidade Federal do Maranhão** está agendada para:
>
> - 📅 Data: **13/10/2026**
> - ⏰ Hora: **16:00**
> - 📍 Endereço: Rua Barão de Itapary 227 - Centro
> - 🏥 Local: Centro Cirúrgico
>
> Chegar 4 horas antes, trazer exames e um acompanhante maior.
>
> Você confirma?

---

### T05 • Confirma disponibilidade cirúrgica

- **Nome:** `confirma_disponibilidade_cirurgica`
- **Objetivo:** Confirmar a disponibilidade para agendamento de cirurgia.
- **Variáveis:**
  - `{{1}}` = Nome do HUF
  - `{{2}}` = Data

**Template com variáveis:**

> O `{{1}}` está organizando a programação cirúrgica. Você teria disponibilidade para `{{2}}`, caso seja chamado(a)?
>
> Esta mensagem não confirma agendamento, nem data definitiva.
>
> **Botões:** `Estou disponível` | `Não poderei comparecer`

**Exemplo com variáveis preenchidas:**

> O **Hospital Universitário Federal** está organizando a programação cirúrgica. Você teria disponibilidade para **27/10/2026**, caso seja chamado(a)?
>
> Esta mensagem não confirma agendamento, nem data definitiva.

---

### T06 • Agradece confirmação e finaliza atendimento

- **Nome:** `agradece_confirmacao`
- **Objetivo:** Agradecer a confirmação de presença e encerrar o atendimento.
- **Variáveis:**
  - `{{1}}` = Telefone de contato do HUF

**Template com variáveis:**

> Presença confirmada. Em caso de dúvidas, ligue para `{{1}}`.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

**Exemplo com variáveis preenchidas:**

> Presença confirmada. Em caso de dúvidas, ligue para **(61) 3255-0000**.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

---

### T07 • Agradece disponibilidade e finaliza atendimento

- **Nome:** `agradece_disponibilidade`
- **Objetivo:** Agradecer a confirmação de disponibilidade para cirurgia e encerrar o atendimento.
- **Variáveis:**
  - `{{1}}` = Telefone de contato do HUF

**Template com variáveis:**

> Disponibilidade confirmada. Em caso de dúvidas, ligue para `{{1}}`.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

**Exemplo com variáveis preenchidas:**

> Disponibilidade confirmada. Em caso de dúvidas, ligue para **(61) 3255-0000**.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

---

### T08 • Agradece resposta e finaliza atendimento

- **Nome:** `finaliza_fluxo`
- **Objetivo:** Agradecer outras respostas além da confirmação e encerrar o atendimento.
- **Variáveis:**
  - `{{1}}` = Nome do HUF
  - `{{2}}` = Telefone de contato do HUF

**Template com variáveis:**

> Recebemos sua resposta e ela será tratada pela equipe do(a) `{{1}}`. Em caso de dúvidas, ligue para `{{2}}`.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

**Exemplo com variáveis preenchidas:**

> Recebemos sua resposta e ela será tratada pela equipe do(a) **Hospital Universitário da Universidade Federal do Maranhão**. Em caso de dúvidas, ligue para **(61) 3255-0000**.
>
> Agradecemos a sua atenção e finalizamos o atendimento.

---

### T09 • Cancela atendimento

- **Nome:** `cancela_atendimento`
- **Objetivo:** Informar o cancelamento de um agendamento para qualquer tipo de atendimento.
- **Variáveis:**
  - `{{1}}` = Nome do paciente
  - `{{2}}` = Nome do HUF
  - `{{3}}` = Tipo de atendimento
  - `{{4}}` = Data
  - `{{5}}` = Hora
  - `{{6}}` = Telefone de contato do HUF

**Template com variáveis:**

> Olá, `{{1}}`!
>
> O(a) `{{2}}` informa que seu agendamento de `{{3}}`, previsto para `{{4}}` às `{{5}}`, foi cancelado.
>
> Não compareça nessa data. A equipe orientará os próximos passos.
>
> Em caso de dúvidas, ligue para `{{6}}`. Agradecemos a sua atenção.
>
> **Botão:** `Estou ciente`

**Exemplo com variáveis preenchidas:**

> Olá, **João da Silva**!
>
> O(a) **Hospital Universitário de Brasília** informa que seu agendamento de **cirurgia**, previsto para **16/11/2026** às **16:00**, foi cancelado.
>
> Não compareça nessa data. A equipe orientará os próximos passos.
>
> Em caso de dúvidas, ligue para **(61) 3255-0000**. Agradecemos a sua atenção.

---

### T10 • Inicia atendimento

- **Nome:** `inicia_atendimento`
- **Objetivo:** Iniciar o atendimento com um paciente individualmente. Pode ser utilizado para retomar uma conversa que foi finalizada após 24 horas sem interação do paciente.
- **Variáveis:**
  - `{{1}}` = Nome do paciente
  - `{{2}}` = Nome do HUF

**Template com variáveis:**

> Olá, `{{1}}`!
>
> Aqui é do(a) `{{2}}`. Temos uma pendência de agendamento ou remarcação do seu atendimento. Podemos iniciar a conversa para verificar?
>
> **Botão:** `Iniciar atendimento`

**Exemplo com variáveis preenchidas:**

> Olá, **Maria de Souza**!
>
> Aqui é do(a) **Maternidade Climério de Oliveira**. Temos uma pendência de agendamento ou remarcação do seu atendimento. Podemos iniciar a conversa para verificar?

---

## Fluxos de mensagens para envio em massa (campanhas)

### F01 • Consentimento e Confirmação de Consulta

- **Objetivo:** Colher o consentimento, confirmar o número correto do paciente e confirmar o agendamento de consulta.
- **Etapas e templates:**
  - Consentimento: `T01`
  - Confirmação da consulta: `T02`
  - Não concordo ou não sou eu: `T08` (resposta registrada)
  - Confirmo presença: `T06` (resposta registrada)
  - Fim de Fluxo: transbordo para atendimento Dialoga

```mermaid
flowchart TD
    A[Consentimento - T01] -->|Concordo| B[Confirmação da consulta - T02]
    A -->|Não concordo| C[Não concordo ou não sou eu - T08]
    A -->|Não sou eu| C
    B -->|Confirmo| D[Confirmo presença - T06]
    B -->|Falar com HUF| E[Fim de Fluxo - Transbordo Dialoga]
```

- **Cabeçalho esperado no arquivo CSV:**
  `num_telefone, HOSPITAL_NOME, PACIENTE_NOME, CONSULTA_ESPECIALIDADE, DATA, HORA, ENDERECO, LOCAL, ORIENTACOES, TELEFONE_CONTATO`

---

### F02 • Consentimento e Confirmação de Exame

- **Objetivo:** Colher o consentimento, confirmar o número correto do paciente e confirmar o agendamento de exame.
- **Etapas e templates:**
  - Consentimento: `T01`
  - Confirmação do exame: `T03`
  - Não concordo ou não sou eu: `T08` (resposta registrada)
  - Confirmo presença: `T06` (resposta registrada)
  - Fim de Fluxo: transbordo para atendimento Dialoga

```mermaid
flowchart TD
    A[Consentimento - T01] -->|Concordo| B[Confirmação do exame - T03]
    A -->|Não concordo| C[Não concordo ou não sou eu - T08]
    A -->|Não sou eu| C
    B -->|Confirmo| D[Confirmo presença - T06]
    B -->|Falar com HUF| E[Fim de Fluxo - Transbordo Dialoga]
```

- **Cabeçalho esperado no arquivo CSV:**
  `num_telefone, HOSPITAL_NOME, PACIENTE_NOME, EXAME_NOME, DATA, HORA, ENDERECO, LOCAL, ORIENTACOES, TELEFONE_CONTATO`

---

### F03 • Consentimento e Confirmação de Cirurgia

- **Objetivo:** Colher o consentimento, confirmar o número correto do paciente e confirmar o agendamento de cirurgia.
- **Etapas e templates:**
  - Consentimento: `T01`
  - Confirmação da cirurgia: `T04`
  - Não concordo ou não sou eu: `T08` (resposta registrada)
  - Confirmo presença: `T06` (resposta registrada)
  - Fim de Fluxo: transbordo para atendimento Dialoga

```mermaid
flowchart TD
    A[Consentimento - T01] -->|Concordo| B[Confirmação da cirurgia - T04]
    A -->|Não concordo| C[Não concordo ou não sou eu - T08]
    A -->|Não sou eu| C
    B -->|Confirmo| D[Confirmo presença - T06]
    B -->|Falar com HUF| E[Fim de Fluxo - Transbordo Dialoga]
```

- **Cabeçalho esperado no arquivo CSV:**
  `num_telefone, HOSPITAL_NOME, PACIENTE_NOME, DATA, HORA, ENDERECO, LOCAL, ORIENTACOES, TELEFONE_CONTATO, CIRURGIA_NOME`

---

### F04 • Consentimento e Confirmação de Disponibilidade Cirúrgica

- **Objetivo:** Colher o consentimento, confirmar o número correto do paciente e consultar a disponibilidade cirúrgica.
- **Etapas e templates:**
  - Consentimento: `T01`
  - Confirmação da disponibilidade cirúrgica: `T05`
  - Não concordo ou não sou eu: `T08` (resposta registrada)
  - Confirmo presença: `T07` (resposta registrada)
  - Não poderei comparecer: `T08` (resposta registrada)

```mermaid
flowchart TD
    A[Consentimento - T01] -->|Concordo| B[Confirmação da disponibilidade cirúrgica - T05]
    A -->|Não concordo| C[Não concordo ou não sou eu - T08]
    A -->|Não sou eu| C
    B -->|Estou disponível| D[Confirmo presença - T07]
    B -->|Não poderei comparecer| E[Não poderei comparecer - T08]
```

- **Cabeçalho esperado no arquivo CSV:**
  `num_telefone, HOSPITAL_NOME, PACIENTE_NOME, DATA, TELEFONE_CONTATO`

---

## Nomenclatura e descrição das variáveis para os arquivos CSV

| Variável | Descrição | Exemplo |
|---|---|---|
| `num_telefone` | Número do WhatsApp do paciente | `5561987654321` |
| `HOSPITAL_NOME` | Nome do HUF | “Hospital Universitário de Brasília” |
| `PACIENTE_NOME` | Nome do paciente | “João da Silva” |
| `CONSULTA_ESPECIALIDADE` | Especialidade da consulta | “Cardiologia” |
| `EXAME_NOME` | Nome do exame | “Eletrocardiograma” |
| `CIRURGIA_NOME` | Especialidade da cirurgia | “Ortopedia” |
| `DATA` | Data do atendimento | “02/10/2026” |
| `HORA` | Hora do atendimento | “13:30” |
| `ENDERECO` | Endereço do HUF | “SGAN 605 - Asa Norte, Brasília – DF” |
| `LOCAL` | Local dentro do HUF (unidade, prédio, andar, sala etc) | “Unidade de Ortopedia, 4º andar, sala 402” |
| `ORIENTACOES` | Orientações do atendimento (preparo, documentos a levar, acompanhante etc) | “Chegar com 1 hora e levar identidade” |
| `TELEFONE_CONTATO` | Telefone de contato do HUF | “(61) 2028-5000” |
