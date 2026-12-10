# whatsapp-tools (HC-UFPE / Rede HU Brasil)

Repositório de **ferramentas práticas, consultas SQL e base de conhecimento** atualmente em uso para preparação, higienização, validação e operacionalização de campanhas de **WhatsApp Business (SERPRO / Meta / Dialoga)** na Rede HU Brasil (EBSERH / HC-UFPE).

---

## Fluxo Operacional Diário (Passo a Passo)

1. **Iniciar o servidor da interface web:** certifique-se de que o arquivo `.env` foi criado na raiz a partir de `.env.example` e dê um duplo clique em [`run_ui.bat`](run_ui.bat) (ou execute `python scripts/ui_server.py`). A interface abrirá em `http://127.0.0.1:8765/`.
2. **Selecionar a consulta SQL:** no painel **0. Extrair do Banco AGHU (SQL)**, escolha o template SQL correspondente à campanha do dia.
3. **Executar a consulta SQL:** clique em **Executar Consulta SQL**. O CSV retornado do AGHU será salvo em uma pasta temporária e definido automaticamente como entrada padrão do próximo passo (guarde ou baixe uma cópia desse primeiro CSV, pois ele também será usado ao final do turno).
4. **Executar o 1º script (*Limpar Orientações*):** clique em **Executar script** para rodar [`clean_orientacoes.py`](scripts/clean_orientacoes.py), gerando o CSV limpo (`*_limpo.csv`) e a planilha Excel destacada (`*_highlighted.xlsx`).
5. **Enviar no Teams:** envie o arquivo Excel (`.xlsx`) gerado no grupo do Microsoft Teams para conferência.
6. **Aguardar aprovação ou ajustes do gestor do processo:**
   - **Se houver alterações no AGHU:** após a correção no sistema, **reinicie o processo** desde a etapa 2 (nova consulta SQL).
   - **Se forem apenas ajustes pontuais para envio:** altere **manualmente o CSV limpo** que será submetido.
7. **Executar o 2º script (*Validar CSV*):** selecione **Validar CSV** ([`validate_csv.py`](scripts/validate_csv.py)) na interface e valide o CSV final antes do upload (use `--fix` se precisar aplicar correções automáticas seguras).
8. **Parar a campanha do dia anterior no SERPRO:** acesse o Módulo de Campanhas do SERPRO e encerre/pare a campanha do dia anterior.
9. **Clonar a campanha de referência no SERPRO:** crie um clone a partir da campanha de referência (**nunca altere a campanha de referência** — trabalhe sempre sobre um clone).
10. **Carregar o CSV e executar a campanha:** importe o CSV validado no clone, confira os dados e dispare/execute a campanha.
11. **Baixar o analytics do SERPRO ao final do turno:** ao término do seu turno, exporte/baixe o CSV de respostas (analytics) da campanha executada.
12. **Executar o 3º script (*Processar as respostas do Serpro*):** na interface web, selecione **Processar as respostas do Serpro** ([`process_respostas_serpro.py`](scripts/process_respostas_serpro.py)), carregue o CSV de respostas baixado do SERPRO e informe em `--source` o **primeiro CSV obtido na consulta SQL** (etapa 3) para preencher `CONSULTA_ESPECIALIDADE` e `prontuario`.
13. **Enviar as respostas no Teams:** pegue a planilha Excel (`.xlsx`) gerada na etapa anterior e envie no **mesmo grupo do Teams** utilizado na etapa 5.

---

## Estrutura do Projeto

```text
.
├── docs/
│   ├── consultas/              # Consultas SQL oficiais (AGHU) e variações por janela (3d / 7d)
│   ├── gestão do projeto/      # Planilha de acompanhamento do piloto (Pediatria)
│   └── sede/                   # Documentação oficial da Sede (EBSERH), checklists e treinamentos
└── scripts/                    # Scripts Python de higienização, validação CSV, destaque Excel e respostas SERPRO
```

---

## O que há em `docs/`

### `docs/consultas/`
Consultas SQL para extração de agendamentos diretamente da base **AGHU (PostgreSQL)**:
- `consultas.sql`, `exames.sql` e `cirurgias.sql`: consultas oficiais distribuídas pela Sede.
- `templates/`: adaptações prontas com janelas de antecedência de **3 dias (D+3 / 72h)** e **7 dias (D+7)** (incluindo o campo `prontuario`) para os templates do catálogo:
  - `T02_confirma_consulta_3d.sql` e `T02_confirma_consulta_7d.sql`
  - `T03_confirma_exame_3d.sql` e `T03_confirma_exame_7d.sql`
  - `T04_confirma_cirurgia_3d.sql` e `T04_confirma_cirurgia_7d.sql`
  - `T05_confirma_disponibilidade_cirurgica_7d.sql`

### `docs/gestão do projeto/`
- `Piloto WhatsApp e Dialoga - Pediatria.xlsx`: controle e planejamento das ações do piloto na Pediatria.

### `docs/sede/`
Documentação institucional, fluxos operacionais, normas e materiais de capacitação da Sede (EBSERH):
- **Normativos e Referência:**
  - `Catálogo de Templates e Fluxos para Comunicação Digital com os Pacientes da Rede HU Brasil.md`: definição oficial dos templates (`T01` a `T10`), fluxos (`F01` a `F04`) e variáveis.
  - `Guia de comunicação digital com pacientes nos fluxos assistenciais da Rede HU Brasil.md`: diretrizes assistenciais e operacionais de comunicação com pacientes.
  - `Nota Técnica SEI nº 10-2026 - Diretrizes Plataforma Multicanal e Anexos.md`: diretrizes formais da plataforma multicanal.
  - `Plano Operacional de Transição.md`: plano de transição operacional.
  - `Resposta e Orientações Atualizadas da Sede.md`: orientações técnicas atualizadas do suporte da Sede (incluindo boas práticas de janela de campanha na Meta/SERPRO).
- **Alinhamento, Checklists e Fluxos Operacionais (`.docx` / `.pptx`):**
  - `Alinhamento_TI_Negocio_WhatsApp_Dialoga.pptx`
  - `Checklist_Validacao_Campanhas_Areas_Negocio.docx` e `Checklist_Validacao_Campanhas_Areas_Negocio_Piloto_Pediatria.docx`
  - `Fluxos_Operacionais_Campanhas_WhatsApp.docx` e `Fluxos_Operacionais_Campanhas_WhatsApp_Piloto_Pediatria.docx`
- **`treinamento/`:** materiais e registros dos 4 encontros de capacitação da Rede HU Brasil:
  - `whatsapp-hubrasil-1-templates.md`
  - `whatsapp-hubrasil-2-modulo-campanhas.md`
  - `whatsapp-hubrasil-3-dialoga.md`
  - `whatsapp-hubrasil-4-tira-duvidas.md`

---

## Como usar os `scripts/`

### Pré-requisitos

- **Python 3.10+** (recomendado **Python 3.12+**)
- Dependências para geração/leitura de Excel e execução de testes:

```bash
pip install openpyxl pytest
```

> **Dica:** `validate_csv.py` utiliza apenas a biblioteca padrão do Python; `openpyxl` é necessário para `highlight_excel_serpro.py`, `process_respostas_serpro.py` e para a saída `.xlsx` de `clean_orientacoes.py`.

---

### 1. `scripts/clean_orientacoes.py` — Limpeza do campo `ORIENTACOES`

Higieniza e padroniza o campo `ORIENTACOES` após a extração do AGHU para atender às regras da Meta/SERPRO:
- Remove ruídos internos/administrativos destinados à equipe médica ou ao solicitante.
- Resolve conflitos de jejum aplicando a regra do maior tempo exigido (`12h > 8h > 4h > sem jejum`), preservando regras específicas por idade/turno quando aplicável.
- Separa frases híbridas antes de resolver conflitos e corrige erros recorrentes de digitação do AGHU.
- Remove duplicidades semânticas (ex.: blocos repetidos de Urina 24h).
- Formata o texto em **linha única** (sem quebras de linha), respeitando o limite de 1024 caracteres do corpo do template da Meta.
- Padroniza o campo `HORA` por turno (`07:00–12:59` → `07:00`; `13:00–19:00` → `13:00`).

**Exemplos de uso:**

```bash
# Limpa um CSV e gera <nome>_limpo.csv + <nome>_highlighted.xlsx
python scripts/clean_orientacoes.py caminho/arquivo.csv

# Define caminhos de saída personalizados
python scripts/clean_orientacoes.py caminho/arquivo.csv -o limpo.csv --excel revisao.xlsx

# Gera apenas o CSV limpo (sem planilha Excel)
python scripts/clean_orientacoes.py caminho/arquivo.csv --no-excel

# Processa todos os CSVs de uma pasta (ignorando arquivos *_limpo.csv)
python scripts/clean_orientacoes.py caminho/pasta_csvs/

# Força o tipo de fluxo para validação do corpo (exames, consultas ou cirurgias)
python scripts/clean_orientacoes.py caminho/arquivo.csv --flow exames
```

---

### 2. `scripts/validate_csv.py` — Validação (e correção) de CSVs de campanha

Valida arquivos CSV de acordo com o Catálogo da Rede HU Brasil, políticas da Meta, regras do Módulo de Campanhas do SERPRO e conformidade com a LGPD:
- Identifica automaticamente o fluxo (`F01` a `F04`) pelo cabeçalho (ou via parâmetro explícito).
- Verifica formatação de telefone (`55 + DDD + 9 + 8 dígitos`), duplicidades de `num_telefone`, campos obrigatórios (incluindo formato/turno de `HORA`), aspas/UTF-8, ausência de dados sensíveis indevidos (LGPD) e termos que disparam bloqueio de marketing na Meta.
- Por padrão roda em **modo somente-leitura**; com `--fix`, aplica correções seguras diretamente no arquivo.

**Exemplos de uso:**

```bash
# Validação somente-leitura (detecta o fluxo pelo cabeçalho)
python scripts/validate_csv.py caminho/campanha.csv

# Especifica explicitamente o fluxo (F01, F02, F03 ou F04)
python scripts/validate_csv.py caminho/campanha.csv --F01

# Aplica correções automáticas seguras no próprio CSV
python scripts/validate_csv.py caminho/campanha.csv --fix

# Valida e, se não houver pendências, copia o CSV limpo para uma pasta de destino
python scripts/validate_csv.py caminho/campanha.csv --fix --pending-dir ./pendentes --department cardiologia
```

---

### 3. `scripts/highlight_excel_serpro.py` — Destaque visual de pendências em Excel/CSV

Analisa planilhas `.xlsx` (abas `cirurgias`, `consultas` e `exames`) ou arquivos `.csv` e gera uma cópia `.xlsx` com **células e linhas coloridas** para revisão rápida das áreas de negócio antes do upload no SERPRO:
- **Telefone inválido** (nulo, fixo ou fora do padrão `55 + DDD + 9 + 8 dígitos`).
- **Telefone duplicado** na mesma aba/lote (risco de sobrescrita de variáveis no SERPRO).
- **Problemas em `ORIENTACOES` / Meta** (quebras de linha ou mensagem renderizada acima de 1024 caracteres).
- **Inconsistências de `HORA`** (formato inválido ou fora da janela esperada).

**Exemplos de uso:**

```bash
# Analisa um arquivo Excel e gera <nome>_highlighted.xlsx
python scripts/highlight_excel_serpro.py caminho/extracao.xlsx

# Analisa um CSV aplicando antes a limpeza de ORIENTACOES
python scripts/highlight_excel_serpro.py caminho/extracao.csv --clean-orientacoes

# Define o nome do arquivo de saída e força o fluxo
python scripts/highlight_excel_serpro.py caminho/extracao.csv -o revisao_serpro.xlsx --flow consultas
```

---

### 4. `scripts/process_respostas_serpro.py` — Consolidação e enriquecimento de respostas SERPRO

Converte CSV(s) de respostas exportados pelo Módulo de Campanhas do SERPRO em uma planilha `.xlsx` formatada (tabela Excel com ajuste automático de colunas):
- Mantém as colunas `numTelefone`, `resposta`, `respostaFlow` e `dataResposta`.
- Adiciona as colunas `CONSULTA_ESPECIALIDADE` e `prontuario`.
- Quando um arquivo de origem do AGHU (`.csv` ou `.xlsx`) é informado via `--source`, cruza os registros pelo número de telefone (`numTelefone` ↔ `num_telefone`, tolerando variações com/sem `55` e 9º dígito) para preencher `CONSULTA_ESPECIALIDADE` e `prontuario`.

**Exemplos de uso:**

```bash
# Converte um CSV de respostas para <nome>_respostas.xlsx
python scripts/process_respostas_serpro.py caminho/respostas.csv

# Enriquece CONSULTA_ESPECIALIDADE e prontuario usando a extração do AGHU
python scripts/process_respostas_serpro.py caminho/respostas.csv --source consultas_limpo.csv

# Consolida todos os CSVs de uma pasta em um único .xlsx personalizado
python scripts/process_respostas_serpro.py caminho/pasta_respostas/ --source consultas.xlsx -o respostas_consolidadas.xlsx
```

---

### Executando pela Interface Web (Drag & Drop)

Para evitar digitar os comandos manualmente, o repositório inclui uma página estática ([`ui/index.html`](ui/index.html)) com um servidor local sem dependências externas ([`scripts/ui_server.py`](scripts/ui_server.py)):

- **No Windows (1 clique):** dê um duplo clique em `run_ui.bat` (ou execute `python scripts/ui_server.py`).
- O navegador abrirá automaticamente em `http://127.0.0.1:8765/`, onde você pode:
  - Extrair dados diretamente do AGHU escolhendo um template SQL (`docs/consultas/`); para isso, copie `.env.example` para `.env` na raiz do projeto e preencha as credenciais do PostgreSQL. O CSV retornado é salvo em pasta temporária e já fica selecionado como entrada padrão de **Limpar Orientações**.
  - Arrastar e soltar os arquivos, escolher o script e as flags, executar e baixar os arquivos gerados.
- Se abrir [`ui/index.html`](ui/index.html) diretamente sem o servidor, a página funciona como gerador de comando (com botões para copiar o comando ou baixar um `.bat`).

---

### Executando os testes automatizados

A pasta `scripts/` inclui testes unitários para os validadores e regras de limpeza:

```bash
pytest scripts/
```
