# Treinamento 3: Dialoga (HU Brasil)

> Fonte: gravação "Treinamento Dialoga" (transcrição .vtt, 1h28).
> Data: não consta no arquivo. Foi numa sexta-feira e o treinamento de módulo de campanhas (08/10/2026) a anunciou para "a semana seguinte"; provavelmente 16/10/2026 `[confirmar]`.
> Condução: abertura pela coordenação de regulação da Sede (contexto da contratação) e demonstração pelo produto Rocket.Chat; apoio da TI da Sede e do Serpro.
> Série: arquivo 3 de 4 (1: templates, 2: módulo de campanhas, 4: tira-dúvidas). Arquivos irmãos em `projetos/whatsapp/whatsapp-hubrasil-*.md`.
> Estado: resumo organizado pela IA a partir de transcrição automática. Itens duvidosos marcados com `[confirmar]`.

## 1. Resumo em 10 linhas
1. O Dialoga é a ferramenta de atendimento (baseada em Rocket.Chat, estilo central de atendimento) que recebe as respostas dos pacientes ao WhatsApp.
2. Existem filas (departamentos) por hospital; todo atendimento entra por uma fila de triagem regional e depois é encaminhado.
3. Perfis: administrador, gerente, monitor e atendente (agente). Atendente pode ser humano ou robô.
4. Hoje o atendente pega a conversa por conta própria na fila; atribuição automática é possível, mas é regra de negócio a configurar.
5. A fila segue ordem cronológica de chegada (primeiro que chega, primeiro atendido).
6. Transferir conversa exige permissão; encerrar exige comentário obrigatório e permite tags.
7. Histórico de mensagens e eventos é imutável e auditável.
8. Painéis em tempo real e relatórios exportáveis estão no perfil de gestão; também há API.
9. Respostas automáticas inteligentes (FAQ por robô) não estão na primeira fase.
10. O sucesso depende de decisões operacionais do hospital: quem monitora, quais filas, quantas licenças.

## 2. Contexto institucional (abertura da coordenação de regulação da Sede)
- A Rede HU Brasil contratou uma plataforma de comunicação digital multicanal para apoiar o contato dos hospitais com o paciente: informar consultas, exames e cirurgias, encaminhar orientações de preparo, confirmar comparecimento, enviar lembretes e apoiar remarcações. A ideia é reduzir o absenteísmo e reaproveitar vagas.
- Contratação direta com o Serpro, em software como serviço, com Notifica BR / Dialoga (WhatsApp e SMS), implantação, manutenção, licenças, customização e capacitação. Nesta fase, Dialoga + WhatsApp. Vigência de 24 meses, prorrogável até 5 anos. O contrato vence em julho de 2027.
- Indicador de resultado: absenteísmo. Linha de base obtida de dados do AGHU por hospital (painel da Sede) e dados declaratórios que os hospitais vão preencher em formulário (orientações em momento oportuno, quando houver data de liberação das licenças).
- Mensagens previstas: 72 horas antes do atendimento por WhatsApp; SMS 24 horas antes em fase futura.
- Escopo contratado (termo de referência elaborado em 2025): o foco é avisar o paciente de consultas, exames e cirurgias, e também auditorias (em outras falas das gravações aparece também um percentual de mensagens para a ouvidoria). Somente isso. A volumetria de mensagens (e o custo, já que cada mensagem é paga) foi dimensionada apenas para esses cenários.
- Qualquer outro cenário não foi contemplado no termo de referência e foge do volume contratado. Exemplos citados na gravação: enviar mensagem a empregados antes de férias, perguntar a residente se vai querer almoço.
- Na renovação, prevista para julho de 2027, será avaliado se há necessidade de ampliar o volume de mensagens e outros cenários.
- Haverá segundo encontro dedicado a dúvidas, com data a divulgar.

## 3. Como as peças se conectam (visão da TI)
- Fase 1: consulta no banco AGHU gera arquivo; o arquivo vai para o módulo de campanhas do Serpro, que dispara; a resposta do paciente cai no Dialoga.
- Seis números de WhatsApp regionais (Sudeste, Centro-Oeste, Nordeste etc.). Na demonstração havia 4 números conectados. Cada número tem uma fila de triagem associada. O Dialoga suporta vários números.
- A conversa pode ser iniciada de duas formas: por estímulo (notificação enviada pela campanha) ou pelo paciente que escreve para o número a qualquer momento.

## 4. Perfis e estrutura
| Perfil | O que faz |
|---|---|
| Administrador | Configura o ambiente inteiro (usuários, departamentos, canais, regras). Hoje fica na equipe da Sede/Rocket.Chat. |
| Gerente | Acesso à área de gestão da operação (central de contatos, monitoramento, relatórios), não necessariamente à configuração do ambiente |
| Monitor | Gestor de um ou mais núcleos de atendimento (unidades de negócio) com as filas desse núcleo; define quem são os atendentes dessas filas; pode atuar como atendente |
| Atendente (agente) | Atende conversas das filas das quais participa. Pode ser humano ou bot; pode estar em várias filas |

- Departamento = fila. Cada fila tem configurações: máximo de atendimentos simultâneos por atendente (acima disso a conversa espera), horários de atendimento por departamento, campos personalizados (por exemplo, dados vindos do AGHU), mensagens automáticas.
- Unidade de negócio (núcleo de atendimento): agrupa departamentos e define o monitor. Aplicável a região, hospital etc.
- Os dados do paciente (nome, telefone) aparecem numa barra lateral; mais informações podem ser trazidas por integração futura.
- Licenças: o Dialoga é licenciado por usuário. A Sede distribuiu licenças entre os hospitais por porte; vários hospitais ultrapassaram a cota informada (ver arquivo 4). Quanto mais descentralizada a operação (mais filas e subfilas), mais licenças são necessárias.

## 5. Atendimento no dia a dia
Fluxo demonstrado:
1. Paciente envia mensagem para o número regional.
2. Resposta automática com menu: escolher estado, depois hospital (fila). Essa triagem automática já está implantada.
3. O paciente cai na fila do hospital e recebe mensagem automática de espera.
4. Quem pertence à fila vê a conversa na barra lateral (se foi adicionado ao departamento). O atendente precisa pegar (atribuir) a conversa. Depois disso só ele tem acesso.
5. Conversa mostra histórico completo e "mensagens de sistema" (quem pegou, quem transferiu etc.), imutável para auditoria.
6. Transferir: para outra fila ou atendente, com comentário de contexto. Exige permissão. Pode haver regras de negócio por fila (de qual fila pode transferir para quais).
7. Encerrar: comentário obrigatório (marcado com asterisco vermelho) e tags opcionais.
8. Pesquisa de mensagens dentro da conversa e recursos semelhantes ao WhatsApp.

Roteamento e fila:
- Ordem: cronológica. Novas mensagens do paciente não mudam a posição. Prioridade por tipo de paciente/fila é possível, mas não está implantada.
- Distribuição automática igualitária entre atendentes disponíveis é possível por configuração; hoje é seleção proativa pelo atendente.
- Sub-filas por departamento ou unidade funcional (por exemplo, imagem x laboratório, ou unidades em endereços diferentes) são possíveis. A criação é do administrador: o hospital abre chamado dizendo quais sub-filas quer e quem participa de cada uma.
- Várias equipes especializadas (consulta, exame, cirurgia): o atendente transfere para a fila correta, desde que tenha permissão. Se não encontra o botão de transferência, falta permissão (o administrador configura).

Atendimento síncrono x assíncrono:
- Disparo de campanha não exige atendentes online. O que exige atendentes é a conversa que o paciente iniciar depois.
- Definir como configurar é regra de negócio: aceitar conversas fora do horário para responder quando voltarem, ou só atendimento síncrono.

Formas de acesso: navegador (endereço: https://hubrasil.dialoga.serpro.gov.br/), aplicativo desktop e acesso mobile.

Áudio: a plataforma recebe e envia áudio de paciente; o atendente ouve o que o paciente mandar.

Falta de internet: se o atendente perde conexão, ao voltar retoma de onde parou. Se o servidor do Dialoga cai, as mensagens ficam retidas na fila do Serpro (broker) e são entregues quando o ambiente voltar. Orientação de contingência é decisão operacional do hospital.

## 6. Gestão e monitoramento
- Central de contatos (Omnichannel): lista conversas em andamento e encerradas, com filtros por período, atendente, status, fila, unidade.
- Monitoramento em tempo real: o gestor pode acompanhar ou entrar na conversa.
- Dashboards: total de conversas, abertas, em espera, número de mensagens, dia e hora de pico, tempo médio de resposta, ranking de atendentes. Podem ser projetados e atualizam sozinhos.
- Relatórios com exportação de métricas e acesso por API para dashboards próprios (não detalhado).
- O monitor só vê departamentos que monitora; o gerente vê tudo.

## 7. O que não está disponível agora
- Respostas automáticas por robô para dúvidas frequentes (previsto para fase futura; é possível usar IA no futuro).
- Integração com AGHU para trazer dados do paciente na tela (prevista no escopo, fase posterior).
- Disparo de mensagens ativas pelo Dialoga em massa (isso é do módulo de campanhas).
- Envio de documentos e comprovantes pela campanha (ver arquivo 4).

## 8. Perguntas feitas e respostas
- O paciente que escolhe o hospital cai direto num atendente? Cai na fila do hospital e um atendente pega.
- Atendimento em fila: conversa visível para todos da fila até alguém pegar.
- Posso pedir documentos na triagem antes de transferir? É possível configurar etapas de triagem automática (inclusive com IA), mas hoje a triagem implantada é o menu de estado e hospital.
- Os agentes precisam estar conectados durante o disparo? Não.
- Qual endereço de acesso e qual navegador? Endereço: https://hubrasil.dialoga.serpro.gov.br/. Não foi indicado navegador específico; há também app desktop e acesso mobile.
- Se um município envia representante que agenda para muitas pessoas: pergunta repassada para a coordenação (não é questão técnica).
- Arquivo do SISREG pode ser usado para disparar? Em tese sim, se exportar CSV com as mesmas colunas exigidas pelo módulo de campanhas; a equipe técnica avalia.
- Chamado de suporte: há atendimento de suporte da plataforma.
- Quando poderão usar? Previsão: até o fim do mês de outubro, liberação de ambiente e licenças. (Depois, o tira-dúvidas confirmou liberação em 09/11/2026.)

## 9. Pontos a confirmar
- Data exata deste treinamento.
- Orientações de contingência (o que o hospital faz se o Dialoga ficar indisponível).
- Regras de roteamento que cada hospital vai adotar (automático ou manual), horários e filas.
- Número de licenças por hospital e processo de ajuste.
