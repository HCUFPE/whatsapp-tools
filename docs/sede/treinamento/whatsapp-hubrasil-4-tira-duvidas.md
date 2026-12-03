# Tira Dúvidas Geral: Projeto WhatsApp HU Brasil

> Fonte: gravação "Tira Dúvidas Geral do Projeto" (transcrição .vtt, 1h57).
> Data: não consta no arquivo. Foi uma sexta-feira anterior a 09/11/2026 (o expositor fala em liberar para todos "na segunda-feira, dia 9 do 11"); provavelmente 06/11/2026 `[confirmar]`.
> Participantes: equipe de TI da Sede (condução), coordenação de regulação, Serpro, Rocket.Chat, e hospitais de várias regiões (perguntas). 468 pessoas ao final.
> Série: arquivo 4 de 4 (1: templates, 2: módulo de campanhas, 3: Dialoga). Arquivos irmãos em `projetos/whatsapp/whatsapp-hubrasil-*.md`.
> Estado: resumo organizado pela IA a partir de transcrição automática. Itens duvidosos marcados com `[confirmar]`.

## 1. Resumo em 12 linhas
1. Liberação geral das licenças e do ambiente prevista para segunda-feira, 09/11/2026. Um hospital do Maranhão já testava antes.
2. Não há ambiente de homologação separado: usa-se o mesmo ambiente, e o que muda entre teste e produção é o número para o qual se envia (equipe interna x paciente).
3. A fase 1 usa o módulo de campanhas com arquivo gerado pela TI local; a fase 2 (envio automático lendo o AGHU) está em desenvolvimento, sem prazo firme.
4. Os fluxos disponíveis são poucos: confirmação de consulta, exame e cirurgia, mais confirmação de disponibilidade cirúrgica (e, em breve, retomada de conversa). Novos fluxos serão pedidos por formulário no CAU e aprovados pela Sede com a Meta.
5. A plataforma não foi desenhada para qualificar listas de espera cirúrgica em massa, nem para enviar PDF, folder ou vídeo no disparo em lote.
6. Telefone: o disparo vai para um único número por paciente (o celular, com tratamento do AGHU para evitar fixo); não há tentativa em vários contatos.
7. Mensagem sem resposta não deve ser entendida como cancelamento (recomendação da nota técnica); cada hospital decide seu fluxo de liberação de vaga.
8. Cancelamento e remarcação em massa: o template de cancelamento ainda não existe; é prioridade.
9. Dialoga: atendente pega a conversa; transferências exigem permissão; sub-filas se pedem ao administrador.
10. Licenças: vários hospitais passaram do número previsto; a Sede vai gerir.
11. Escopo do contrato é só consulta, exame e cirurgia (e ouvidoria).
12. Deve-se montar um POP e um catálogo de fluxos, e a Sede vai divulgar documento visual enquanto a nota técnica tramita para assinatura.

## 2. Visão geral do processo (explicação inicial)
- Segunda etapa do projeto: mensagens enviadas automaticamente a partir de dados dos pacientes do AGHU (API em desenvolvimento). Enquanto isso, o módulo de campanhas (Serpro): monta fluxo de mensagens com templates do WhatsApp, carrega arquivo com os atendimentos e dispara em massa (por exemplo, para todos que têm procedimento em 3 dias; o prazo é só exemplo, a nota técnica propõe prazos por tipo).
- A TI local foi treinada para isso. Paciente confirmando: o atendimento "encerra" ali. Paciente que não pode comparecer: opção de falar com o hospital, a mensagem volta para o Dialoga, na fila do hospital, e atendentes respondem.
- Tipos de atendimento iniciais: consultas, exames, cirurgias e a confirmação de disponibilidade do paciente para a programação cirúrgica semanal (com data prevista e vínculo com a LEC).

## 3. Perguntas e respostas por tema

### 3.1 Escopo e fluxos disponíveis
- Só lembretes? Começa com consulta, exame, cirurgia e confirmação de disponibilidade cirúrgica. Outros fluxos virão por sugestão.
- Como pedir fluxo novo? Formulário no CAU: o hospital descreve a necessidade e sugere o texto; a Sede analisa e aprova com a Meta; a TI insere e fica disponível para toda a rede. Recomenda-se um catálogo de fluxos e templates e consultar o catálogo antes de pedir novo.
- Contrato: só consultas, exames e cirurgias (e percentual de ouvidoria). Mensagens internas (RH, férias, etc.) estão fora da volumetria. Nova avaliação em julho/2027.
- Template genérico? Não: a ideia é ter muitos templates específicos, que vão sendo criados conforme a demanda, cada um com suas variáveis (consulta, exame, cirurgia, preparo).
- Template de exemplo (consulta): variáveis especialidade, nome do hospital, data, hora, endereço e local dentro do hospital, e uma variável para orientações de preparo (vazia se o AGHU não tiver). Tem botão para falar com o hospital.

### 3.2 Lista de espera cirúrgica (LEC) e qualificação
- Pergunta: usar a plataforma para atualizar listas antigas (por exemplo, 1.800 pacientes, saber se ainda aguardam, se operaram em outro lugar). Esse volume foi o que causou bloqueios de números nos hospitais.
- Resposta: o fluxo dedicado a qualificação de lista não existe. O template de "confirmação de disponibilidade" já existente é para programação semanal próxima, com data. Pode-se usar o template inicial de conversa ("este é o número do hospital digital, confirma se é você") e abrir janela, mas isso não confirma agendamento. Para um fluxo específico de qualificação será preciso pedir novo template pelo CAU. Houve apoio de que esse fluxo é fundamental na transição para a LEC.
- Quem tem o fluxo cirúrgico próprio (contato primeiro, lançar no sistema só depois da confirmação) vai ter retrabalho se agendar antes de confirmar. O manual da jornada cirúrgica (norma 01 de 2026) traz recomendações de antecedência de contato por etapa; para consultas e exames, os prazos são sugestão e cada hospital adapta.
- Pacientes que moram longe podem precisar de aviso com mais antecedência (transporte): o prazo não é fixo; o disparo pode ser feito com a antecedência que o hospital definir, respeitando que não se deve mandar a mesma mensagem repetida.

### 3.3 Dados do AGHU, telefone e arquivo
- Telefone: o AGHU tem campos de celular e residencial; a extração trata para pegar o celular e evitar fixo. Pergunta sobre pegar também recado e residencial que comece com 9: é um ajuste de consulta que a TI de cada hospital pode fazer.
- Só um número é usado por paciente; não há sequência de tentativas por vários números. Por isso é importante atualizar o cadastro na presença do paciente.
- Pode vir de outros sistemas? Sim: qualquer sistema (legado, LEC, SISREG), desde que o arquivo respeite colunas e nomes do cabeçalho exigido pelo módulo de campanhas. O próprio módulo mostra o cabeçalho esperado. Também foi dito que dados de exames não vêm bem do SISREG e que a TI precisa avaliar caso a caso.
- Cancelamento no AGHU: foi dito que a consulta cancelada aparece em estado "cancelado" no banco, mesmo que suma da tela. A Sede vai confirmar `[confirmar]`. Ao estornar a consulta no AGHU antes de avisar, a TI pode perder a informação; o ideal é avisar antes de estornar.
- Planilha é editável antes do envio (trocar telefone, data, horário), e a área de negócio deve validar antes do disparo.
- Frequência: ideal é extração diária; consultas desmarcadas no mesmo dia exigem envio pontual.

### 3.4 Cancelamento, remarcação e mensagens múltiplas
- Template de cancelamento: não existe ainda; é prioridade (inclusive remarcação).
- Cancelamento em massa vs pontual: sugestão de acumular por turno (fim da manhã, fim da tarde) e enviar em bloco, com alinhamento entre a TI e a área de negócio. Cancelamento de última hora (médico avisa agora) é mensagem individual pelo Dialoga, com template aprovado, e não pelo módulo de campanhas.
- Remarcação: pode-se montar planilha com nova data, hora e local e criar template específico; um envio por dia costuma bastar.
- Paciente com várias consultas no mesmo dia: o módulo grava um registro por telefone e as variáveis se sobrescrevem. Opções discutidas: enviar uma campanha por procedimento em horários diferentes (por exemplo, esperar o paciente visualizar); criar template específico "mais de um procedimento"; evolução futura com WhatsApp Flows (formulário no WhatsApp para confirmar cada consulta). Ainda sem solução definitiva.
- Múltiplos exames com preparos longos: sugestão de mensagem curta "leia o preparo que você recebeu" ou colocar um link em botão (parte fixa da URL + parte dinâmica por preparo) para PDF hospedado. Mídia no cabeçalho também é possível; links em botão são mais seguros que no corpo.

### 3.5 Resposta, confirmação e liberação de vaga
- Quem registra a confirmação? O relatório da campanha mostra cliques e respostas; quem trata é a área de negócio, pois cada hospital se organiza diferente (com ou sem núcleo interno de regulação). A TI precisa de um fluxo com o negócio para repassar relatório de confirmados e não respondentes.
- Preciso estornar consulta de quem não respondeu em 24 ou 48 horas? A plataforma não faz isso e a nota técnica recomenda não supor ausência. Tecnicamente, a TI local pode extrair o relatório de não respondentes e a área de negócio decide o que fazer; é necessário fluxo local, inclusive tentativa por telefone antes de liberar vaga (especialmente em pacientes oncológicos e preparo longo). Pode haver recomendação específica na nota técnica.
- Paciente sem WhatsApp ou número incorreto: o fluxo tem opção "não sou eu"; também há solução de SMS prevista; quem não autorizou receber WhatsApp recebe mensagem com outros canais de contato do hospital.
- Qual é a regra de consentimento? A primeira mensagem pede consentimento; negativas ficam registradas e o AGHU terá campo para guardar (ver arquivo 2).
- Comprovante de marcação (PDF) para transporte de paciente do interior: por enquanto só mensagem; a TI pode usar o relatório de confirmados para enviar o PDF de outra forma, e isso será desenhado depois.
- Preparo de exames: o campo "orientações" do AGHU é longo e texto único; se houver vários exames, a mensagem fica grande. Tratamentos possíveis: aviso padrão com link.
- Campos personalizados no Dialoga para guardar se o paciente quer reagendar: foi levantada a ideia; a resposta de campo personalizado e comentário do atendente ficam registrados (ver arquivo 3).

### 3.6 Dialoga (atendimento)
- Resposta do paciente cai na fila do hospital e é atribuída pelo atendente (ver arquivo 3).
- Filas: triagem, cirurgia, exame etc.; um monitor pode remanejar entre filas. Atendente pode transferir direto para outro atendente; para fila, o ideal para manter ordem cronológica.
- Atribuição automática: possível por configuração (regra de negócio); hoje o atendente escolhe.
- Subfilas por unidade funcional ou prédio: possíveis, pedidas por chamado ao administrador (equipe da Sede); mais subfilas exigem mais licenças.
- Quem concede permissão de transferência: administrador (quem tem perfil gerencial).
- Hospitais estão com todos com perfil de triagem; sugestão de criar equipes especializadas por assunto.
- Iniciar conversa pelo atendente: exige template (regra da Meta) fora da janela de 24h; template de retomada de conversa será cadastrado e usado nesses casos (a Sede disse que cadastraria no mesmo dia).
- Mensagem individual (convite de vaga, cancelamento de última hora): criar template específico e usar pelo Dialoga.
- Áudio: depois que a janela está aberta, pode áudio e vídeo; no primeiro contato por template só mídia padrão no cabeçalho.
- Representantes de município que agendam várias pessoas: sem tratamento específico até agora.
- Suporte: há equipe de suporte; pedir para abrir chamado com a urgência correta (sugestões como prioridade baixa; "urgente" tem SLA de 15 minutos, não usar para sugestão).

### 3.7 Contratação, licenças e liberação
- Licenças: alguns hospitais (cerca de 15) excederam a quantidade proposta; a Sede vai controlar, pois ainda liberará acesso à ouvidoria, e pode retirar de quem excedeu. Dois hospitais não indicaram nenhum monitor; foi pedido que cada hospital indique um ou dois monitores.
- Cada hospital precisa informar os atendentes (formulário já enviado).
- Disponibilização de manual e do treinamento: gravações no SharePoint da equipe "plataforma multicanal" no Teams; a Sede incluiu todos os cadastrados nessa equipe e pede para usar como fórum. Não é permitido compartilhar documentos no chat do evento por haver pessoas externas.
- Nota técnica: ainda tramitando assinatura em vários departamentos; enquanto isso a Sede vai produzir documento visual com as informações principais.
- Aviso: fluxos aprovados pela Sede com a Meta; a Sede quer a primeira semana de uso para surgirem novas dúvidas e ideias de fluxos.

### 3.8 Pontos importantes sobre a plataforma e a Meta
- Mensagem de template tem uma vida útil de cerca de 48 horas.
- Confirmar disponibilidade com muita antecedência não é o objetivo do template atual de disponibilidade (programação semanal próxima).
- Um expositor do hospital disse que a plataforma não substitui o dispositivo de qualificação de lista, mas pode servir de apoio.
- Links: preferir botão; o Serpro e a Meta têm regras de verificação; futuramente a Sede pretende obter o selo de conta oficial por número e fazer campanha de divulgação dos números oficiais.
- Responsabilidade LGPD: o conteúdo trafega criptografado; o hospital e a Sede são responsáveis pelo conteúdo nas pontas.
- Pacientes que não leem: lembrar de alternativas (áudio, vídeo em cabeçalho, pessoas atendendo).

## 4. Decisões e encaminhamentos anotados na reunião
| Item | Responsável | Prazo / observação |
|---|---|---|
| Liberar licenças e ambiente para todos os hospitais | Sede e Serpro | 09/11/2026 |
| Criar formulário no CAU para sugerir novos fluxos | Sede | A divulgar |
| Cadastrar template genérico de retomada de conversa | TI da Sede | Segundo disseram, no mesmo dia da reunião |
| Priorizar template de cancelamento (e remarcação) | Sede | Já no radar, sem data |
| Elaborar POP/manual para TI local e orientar fluxo com área de negócio | Sede | Anotado como encaminhamento |
| Criar catálogo de fluxos e templates | Sede | Sugerido, sem data |
| Documento visual com as informações principais (enquanto a nota técnica tramita) | Sede | Sem data |
| Hospitais indicarem monitores (dois hospitais sem monitor) | Hospitais | Sem data |
| Validar planilha do negócio antes de cada disparo | Hospitais (negócio e TI) | Rotina |
| Revisar modelo de gestão da WABA compartilhada e das permissões | Sede | "Nas próximas semanas" |
| Primeiro uso em produção | Hospitais | Semana a partir de 09/11/2026 |

## 5. Observações para o HC-UFPE (inferência, validar com o Daniel)
Nada neste arquivo diz o que o HC-UFPE decidiu. Pontos que costumam virar tarefa local: indicar monitor(es) e atendentes e conferir cota de licenças; definir com a área de negócio (regulação, ambulatório, cirurgia) quem valida o CSV e quem registra no AGHU; checar qual campo do AGHU traz telefone e preparo; definir regra para não respondentes; pedir ao CAU novos fluxos (qualificação de lista cirúrgica, cancelamento).

## 6. Pontos a confirmar
- Data exata do evento.
- Comportamento do cancelamento no banco do AGHU (se a consulta cancelada permanece com status).
- Prazos de antecedência recomendados por tipo de atendimento (estão na nota técnica ainda não publicada).
- Se envio de folder, vídeo ou PDF no disparo em lote é de fato impossível, ou só pelo conteúdo do CSV: a resposta mistura "só mensagem" com a possibilidade de mídia no cabeçalho do template e link em botão.
- Ordem de grandeza e distribuição de licenças.
