# Integração TI & Negócio: Mensageria e Plataforma Dialoga

**Plano Operacional de Transição para a Automação Assistencial**  
*Um guia tático para conectar sistemas (AGHU), ferramentas (Módulo de Campanhas) e pessoas (Áreas de Negócio).*  
Ministério da Saúde | Empresa Brasileira de Serviços Hospitalares

---

## 1. A ponte entre a operação contingencial e a automação total

| Etapa | Fase Atual (Foco Operacional) | Fase Futura (Automação API) |
|---|---|---|
| **Origem** | Extração manual/semi-automatizada (Scripts SQL) pela TI Local. | Extração direta, contínua e assíncrona (API nativa do AGHU). |
| **Disparo** | Upload de CSV e agendamento no Módulo de Campanhas (Serpro). | Automático via gatilhos de eventos no prontuário eletrônico. |
| **Tratamento** | Filtragem técnica manual e validação cruzada obrigatória pelo Negócio. | Validação e higienização automática por regras de negócio nativas. |

> A disciplina operacional exigida hoje garante a qualidade e a higienização dos dados necessárias para a automação assíncrona de amanhã.

---

## 2. O escopo de arranque foca exclusivamente em quatro jornadas assistenciais

1. **Confirmação de Consultas**
2. **Confirmação de Exames** — Foco em exames simples e complexos.
3. **Cirurgias Eletivas**
4. **Disponibilidade Cirúrgica** — Pacientes originados da Lista de Espera Cirúrgica (LEC).

> **VEDAÇÃO ESTRITA:** É expressamente proibido o uso de mensagens genéricas ou a criação local de templates não homologados pela Sede. O descumprimento gera risco crítico de denúncias de SPAM e bloqueio dos números pela Meta.

---

## 3. A validação cruzada é o coração da governança intersetorial

- **TI Local (Tecnologia):**
  - Responsável pela extração técnica (AGHU/LEC).
  - Executa upload e disparo em massa no Serpro.
- **Área de Negócio (Regulação/Ambulatórios):**
  - Afere pertinência clínica e ausência de duplicidades.
  - Atende transbordos e registra desfechos no Dialoga.

> **Validação Cruzada (OBRIGATÓRIA):** Nenhum disparo ocorre sem o "de acordo" formal do setor assistencial. A TI formata o dado; o Negócio atesta a validade clínica.

- **SEDE:** Guardiã da Infraestrutura
- **META:** Padronização e Homologação

---

## 4. A esteira operacional: do banco de dados ao desfecho clínico

```mermaid
flowchart LR
    A[1. Origem<br/>Extração SQL/LEC AGHU<br/>filtros de antecedência - TI] --> B[2. Filtro<br/>Higienização técnica e<br/>Validação Cruzada - TI + Negócio]
    B --> C[3. Motor Ativo<br/>Upload no Módulo de<br/>Campanhas Serpro]
    C --> D[4. Interação WhatsApp<br/>Caminho A: Confirmação<br/>= Fim do fluxo]
    D --> E[5. Transbordo Receptivo<br/>Caminho B: Dúvida ou Reagendamento<br/>Transferência para Plataforma Dialoga]
    E --> F[6. Desfecho<br/>Atendimento humano, orientação<br/>e atualização AGHU/LEC - Negócio]
```

---

## 5. Salvaguarda Crítica: O silêncio do paciente jamais equivale a um cancelamento

**NÃO autoriza o cancelamento automático ou estorno da vaga. Não podemos supor a ausência do paciente.**

1. **Se:** Paciente não interage com o bot no WhatsApp.
2. **Então:** A vaga é estritamente **MANTIDA** no AGHU.
3. **Passo Seguinte:** Acionar protocolo local de busca ativa (ex: contato telefônico direto via STCOR).
4. **Decisão:** Liberação de vaga ocorre **EXCLUSIVAMENTE** após deliberação formal do comitê assistencial.

---

## 6. Anatomia do Template: A engenharia por trás do disparo ativo

Exemplo de template ativo:

> Olá `{1}`, identificamos seu agendamento para `{2}`, no dia `{3}`, às `{4}`, no `{5}`. Orientações: `{6}`. Por favor, confirme sua presença...
>
> **Botões:** `[Confirmar Presença]` | `[Falar com o Hospital]`

Mapeamento das variáveis:
- `{1}`: Nome do Paciente (Sanitizado)
- `{2}`: Especialidade / Procedimento
- `{3}`: Data (`DD/MM/AAAA`)
- `{4}`: Hora (`HH:MM`)
- `{5}`: Localização Física (Unidade/Andar)
- `{6}`: Orientações de Preparo

**Segurança e Links:**
- Proibido mídias diretas na primeira mensagem.
- URLs longas ativam filtros de phishing.
- Preparos complexos em PDF devem usar **Botões de URL Dinâmica** aprovados no cabeçalho/rodapé.

---

## 7. Navegando a restrição da Meta: A janela de 24 horas e a chave de retomada

- **> 24h (Janela Fechada):** Bloqueio automático pela Meta. Envio de texto livre desativado.
- **< 24h (Janela Aberta):** Permite envio livre de textos, PDFs, áudios e vídeos pelos agentes na Plataforma Dialoga.

**A Chave de Desbloqueio:**
1. Para reativar o chat, é obrigatório disparar o **Template de Retomada**:
   > Olá `{1}`, aqui é do `{2}`. Gostaríamos de dar continuidade ao seu atendimento... Você deseja prosseguir?
   >
   > **Botão:** `[Sim, continuar atendimento]`
2. Texto livre é liberado **APÓS** o clique do paciente.

---

## 8. Engenharia de Dados: O algoritmo de higienização de contatos

Pipeline de dados (`AGHU Raw Data` → `CSV File`):

1. **Varredura Sequencial:** Analisar na ordem `Celular -> Residencial -> Recado`.
2. **Validação do Nono Dígito:** Regex `^1-9{2}90-9{8}$` *(conforme slide; padrão brasileiro DDD + 9 + 8 dígitos)*.
3. **Exclusão de Fixos:** Descarte de números iniciados entre `2` e `5`.

| Cabeçalho CSV (Origem) | Variável Destino |
|---|---|
| `paciente_nome` | Variável `{1}` |
| `procedimento_nome` | Variável `{2}` |
| `data_atendimento` | Variável `{3}` |
| `orientacoes_preparo` | Variável `{6}` |

---

## 9. Resolução de Exceções: Sobrescritas e imprevistos de última hora

### Múltiplos Agendamentos
- **Risco de Sobrescrita:** Disparar múltiplas linhas para o mesmo telefone no mesmo lote sobrescreve variáveis.
- **Solução Operacional:** Clonar a campanha e realizar disparos defasados (Manhã/Tarde) ou concatenação híbrida das especialidades na Variável `{2}` via script.

### Emergências e Cancelamentos Súbitos
- **Problema:** Atestados médicos súbitos não podem esperar a rotina de extração diária.
- **Solução Operacional:** Acionar TI Local para disparo emergencial em lote único no fim do turno **OU** utilizar contato direto individual via Dialoga.

---

## 10. Plataforma Dialoga: Arquitetura de triagem e hierarquia de perfis

```mermaid
flowchart TD
    Bot[Bot de Transbordo] --> Geral[Fila Geral Hospital]
    Geral --> Amb[Subfila Ambulatório]
    Geral --> Img[Subfila Imagem]
    Geral --> Cir[Subfila Cirurgia]
```

- **Roteamento configurável:** Conversas devem ser direcionadas à Unidade Funcional para evitar gargalos.

**Hierarquia de perfis:**
- **Administrador:** Configuração global, regras de roteamento (manual/automático) e controle do teto de licenças.
- **Monitor:** Supervisão, triagem de entrada e redistribuição ativa entre setores.
- **Agente (Atendente):** Operador final que interage com o paciente e registra desfecho.

---

## 11. Governança Local: Monitoramento estrito e capacidade finita

- **A Dor Operacional:** Na fase preparatória, unidades estouraram o teto de licenças pagas ao operar sem supervisão de inativos.

**Audit Checklist:**
- **Monitores Nomeados:** Obrigatório designar de 1 a 2 Monitores formais por unidade para gerenciar a operação.
- **Capacidade Finita:** O volume de licenças do Dialoga é pago, finito e controlado estritamente pela Sede.
- **Rotina de Limpeza:** Monitores devem inativar imediatamente cadastros obsoletos (férias, desligamentos) para respeitar a cota.

---

## 12. A regra de ouro da expansão: Consulte o catálogo antes de solicitar novos fluxos

1. **Verificação Obrigatória:** Consultar o Catálogo Global da Rede no MS Teams. Pedidos duplicados serão encerrados.
2. **Abertura via CAL:** Uso do formulário de mensageria com justificativa clínica e 6 variáveis propostas.
3. **Validação da Sede:** Análise de viabilidade assistencial, padronização jurídica e LGPD.
4. **Homologação e Publicação:** Submissão à Meta e posterior publicação no Catálogo Global para toda a rede.

---

## 13. Matriz de Suporte e SLA: Protegendo a resposta a incidentes críticos

- **Urgente / Crítico (SLA 15 Minutos) — Uso Exclusivo:** Queda total do Dialoga, inoperabilidade do Módulo de Campanhas ou falha massiva de BD. Aciona plantão. O uso indevido compromete emergências reais.
- **Prioridade Normal / Baixa:** Solicitação de novos templates, ajustes de filas, dúvidas operacionais e sugestões de melhoria.

**O Ecossistema de Conhecimento (MS Teams):**
- A equipe **Plataforma Multicanal** centraliza POPs, gravações de treinamentos, gabaritos CSV e fórum inter-hospitalar de boas práticas.

---

## 14. A nova era da gestão assistencial: Precisão, integração e cuidado

Núcleo: **Desfecho do Paciente** — sustentado por **Tecnologia (TI Local)**, **Estratégia (Sede)** e **Cuidado Humano (Negócio)**.

- A automação não substitui a regulação; ela amplifica a capacidade humana de intervir onde é mais necessário.
- O sucesso depende vitalmente do rigor da TI na higienização de dados e do compromisso do Negócio com a validação cruzada.
- Juntos, protegemos os ativos digitais da instituição e asseguramos que nenhuma vaga e nenhum paciente sejam perdidos.
