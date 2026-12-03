# Treinamento 1: Templates de Mensagens WhatsApp (HU Brasil)

> Fonte: gravação "Treinamento HU Brasil - Templates de Mensagens WhatsApp" (transcrição .vtt, 1h48).
> Data: 07/10/2026. Condução: Serpro (consultor da plataforma WhatsApp Business), com abertura da equipe de TI da Sede e participação da coordenação de regulação.
> Série: este é o arquivo 1 de 4 (2: módulo de campanhas, 3: Dialoga, 4: tira-dúvidas). Arquivos irmãos em `projetos/whatsapp/whatsapp-hubrasil-*.md`.
> Estado: resumo organizado pela IA a partir de transcrição automática. Pontos ambíguos estão marcados com `[confirmar]` e listados no fim.

## 1. Resumo em 10 linhas
1. A Rede HU Brasil contratou do Serpro (desde 2025, vigência até 2027) o envio de mensagens por WhatsApp (e SMS), mais a ferramenta de atendimento Dialoga (baseada em Rocket.Chat).
2. O escopo de volumetria foi dimensionado só para avisar paciente sobre consultas, exames e cirurgias (mais um percentual para ouvidoria). Qualquer outro uso (ex.: RH falando com colaboradores) está fora do escopo.
3. Para iniciar conversa com o paciente é obrigatório usar um template aprovado pela Meta.
4. Existe uma única conta WhatsApp Business (WABA) para a rede, com 6 números regionais. Todos os hospitais compartilham os mesmos templates.
5. Template classificado como marketing custa de 9 a 10 vezes mais que utilidade e aumenta risco de denúncia e bloqueio.
6. Por isso o texto deve ser de utilidade: vinculado a um atendimento específico daquela pessoa, sem promoção, sem convite genérico.
7. Há limites técnicos (caracteres, mídia, botões) e validações automáticas da Meta.
8. Template pode levar de 10 minutos a 24 horas para aprovar e, ao ser editado, fica congelado por 24 horas.
9. Nome do template segue padrão: sigla do hospital primeiro, minúsculo, sem espaço.
10. Quem cria os templates, no começo, é a TI; a Sede revisa conteúdo, privacidade e operação antes do cadastro.

## 2. Contexto do projeto
### 2.1 Contrato
- Contratação direta com o Serpro, modelo de software como serviço. Assinatura em 2025, vigência prevista até julho/2027 (24 meses, prorrogável até 5 anos; aditivo de até 25%).
- Escopo contratual: Notifica BR / Dialoga, WhatsApp e SMS, implantação, manutenção, licenças, customização e capacitação. Neste primeiro momento, só Dialoga + WhatsApp (SMS vem depois).
- Execução atrasou por mudança de regras da Meta: antes cada hospital teria sua própria WABA; a Meta limitou o número de contas no portfólio e a estratégia foi refeita.

### 2.2 Arquitetura adotada
| Peça | O que é | Quem opera |
|---|---|---|
| WABA única (gerenciador de negócios da Meta) | Onde os templates são criados e aprovados. Conta única para a rede. | Sede/TI |
| 6 números de WhatsApp, por região | Número de onde saem as mensagens. A resposta do paciente chega na fila do hospital correto. | Sede |
| Módulo de Campanhas (Serpro) | Dispara mensagens em lote a partir de arquivo CSV. Ver arquivo 2. | TI local |
| Dialoga (Rocket.Chat) | Atendimento humano das respostas, com filas por hospital. Ver arquivo 3. | Atendentes, monitores |

### 2.3 Fases do projeto
- Fase 1 (agora, manual): TI local extrai dados do AGHU (consulta no banco, gera CSV), carrega no módulo de campanhas e dispara. Resposta cai no Dialoga.
- Fase 2 (em construção, previsão até o fim de 2026): ferramenta centralizada que lê as bases AGHU da rede e dispara sozinha, de um ponto único.
- Trilha de treinamento: 07/10 templates, 08/10 módulo de campanhas, semana seguinte Dialoga. Expectativa de uso em produção na semana do dia 19/10/2026.

## 3. Conceitos da plataforma WhatsApp Business
- Aplicativo comum do WhatsApp (ou WhatsApp Web) não é a plataforma. A plataforma WhatsApp Business é uma API corporativa (mensageria + gestão), usada com um sistema de atendimento plugado (aqui, o Dialoga). Permite escala, controle, rastreabilidade, administração de usuários e elementos interativos (botões, formulários).
- Janela de atendimento: período de 24 horas aberto quando o paciente envia uma mensagem. Dentro da janela, o hospital pode mandar texto livre. Fora dela, só template aprovado.
- Mensagem enviada pelo hospital, sozinha, não abre nem reinicia a janela. Só a resposta do paciente abre. Por isso botão de resposta rápida é útil: incentiva o paciente a responder.
- Template de retomada: quando a janela fechou e o hospital quer continuar a conversa, envia template aprovado (geralmente com botão "falar com..."). Quando o paciente clica, abre nova janela.

## 4. Tipos de mensagem e categorias
Quatro tipos de mensagem:
| Tipo | Quando | Precisa de template? |
|---|---|---|
| Serviço | Resposta a quem iniciou a conversa, dentro da janela de 24h (texto livre, bot, FAQ, script do atendente) | Não |
| Utilidade | Atualização ou ação sobre um atendimento específico daquele cidadão, sem promoção | Sim |
| Marketing | Divulgação, convite geral, engajamento, promoção | Sim (e é bem mais caro) |
| Autenticação | Código único de verificação, texto praticamente fixo | Sim (uso muito restrito) |

"Serviço" não é categoria de template; as categorias de template são utilidade, marketing e autenticação.

### 4.1 Utilidade x marketing: o critério
- Utilidade: finalidade operacional, vínculo claro com consulta, cirurgia ou pedido concreto do paciente. A mensagem só faz sentido para aquela pessoa. Exemplos: consulta agendada, lembrete, mudança de horário, orientações de preparo, confirmação, pesquisa sobre uma consulta já realizada em data identificada.
- Marketing: divulgar, promover ou gerar engajamento; convite geral; algo que serve para qualquer pessoa se trocar o nome. Colocar o nome da pessoa não torna utilidade.
- Conteúdo misto vira marketing: lembrete de consulta + "conheça nossos novos serviços" é classificado como marketing.
- A Meta avalia o conteúdo completo (cabeçalho, corpo, rodapé, mídia e botões). Texto neutro com botão promocional também derruba para marketing.
- A Meta pode reclassificar depois da aprovação, e a diferença aparece na fatura do fim do mês.
- Alerta de saúde pública ou vacinação: depende do conteúdo. Se específico (para aquele usuário, local e data definidos) pode ser utilidade. Se genérico ("venha se vacinar"), é marketing.
- Pesquisa de satisfação: utilidade se vinculada a atendimento específico daquele usuário em data identificada. Pesquisa geral sobre o hospital é marketing.

### 4.2 Gatilhos que costumam derrubar para marketing
Palavras como "participe", "aproveite", "não perca o prazo"; excesso de exclamações (já houve caso de duas exclamações reclassificarem); emojis de alerta; frases promocionais no final; variável escondendo texto promocional (a Meta barra variável no início e no fim justamente por isso, e reclassifica depois).

## 5. Ciclo de criação e manutenção de um template
1. Identificar caso de uso, finalidade, público e responsável.
2. Redigir: texto, variáveis necessárias, ações esperadas (botões).
3. Revisão pela Sede (conteúdo, privacidade e operação). Pode concluir que o caso de uso não cabe por volumetria ou processo.
4. Cadastro no gerenciador da WABA, escolhendo categoria (mesmo escolhendo utilidade, a Meta pode classificar como marketing) e idioma. Atenção: idioma padrão é inglês, trocar para português (Brasil).
5. Análise da Meta (10 minutos a 24 horas; marketing costuma sair mais rápido, utilidade um pouco mais devagar). Validações em tempo real barram, por exemplo, variável no início ou no fim do texto.
6. Teste, uso em campanha, monitoramento e versionamento. Se os dados mostram que o paciente não está confirmando, revisar texto ou fluxo.

Regras e dicas:
- Variáveis precisam de exemplos; usar dados fictícios, nunca dados reais de paciente.
- Editar template aprovado reenvia para análise e congela novas edições por 24 horas. Enquanto está em fase experimental, criar com sufixo de versão (v1, v2, v3) e só cadastrar a versão definitiva após validar com a direção e fazer teste A/B.
- A redação deve ser feita pelo time de negócio (quem conhece agendamento), não pelo time de marketing, que tende a usar palavras que a Meta classifica como marketing.
- Mais de um template em campanha: templates e fluxos devem ser o mais padronizados possível para a rede.

### 5.1 Quem faz o quê
| Etapa | Quem |
|---|---|
| Identificar caso de uso, finalidade, público e responsável | Sede (coordenação de regulação) com os hospitais; a Sede já vinha fazendo esta fase |
| Redigir o texto | Time de negócio (quem conhece agendamento). A coordenação de regulação da Sede já redigiu textos-base para consulta, cirurgia e exame. Não deve ser o time de marketing |
| Sugerir fluxo ou template novo | Hospital, por formulário no CAU (descreve a necessidade e sugere o texto) |
| Revisar conteúdo, privacidade e operação | Sede, antes do cadastro; também aprova junto à Meta |
| Cadastrar o template na WABA da rede | TI da Sede, inicialmente (exige destreza maior). Serpro dá apoio e criou os exemplos dos treinamentos |
| Análise e aprovação final | Meta |
| Campanha com templates já prontos | Sede tenta deixar pronto; o hospital clona a campanha e anexa o CSV |
| Disparo | TI local do hospital, com validação do CSV pela área de negócio |
| Repasse da criação de templates a outros | Sede informou que fará repasse depois do período inicial; sem data nem desenho definidos |

Pontos em aberto: não está claro se a TI do hospital poderá criar templates por conta própria (foi dito que todos terão permissão de mexer na mesma conta, mas o fluxo normal é pedir pelo CAU); e templates podem ser criados tanto no ambiente do Serpro quanto no gerenciador da Meta, sendo o da Meta recomendado para os mais complexos.

## 6. Anatomia e limites de um template
| Elemento | Obrigatório? | Limites e regras |
|---|---|---|
| Cabeçalho | Opcional | Texto (até 60 caracteres, e a variável conta no limite depois de preenchida) OU mídia. Não os dois. Fica em negrito no topo e não consome caracteres do corpo. |
| Mídia no cabeçalho | Opcional | Imagem JPEG ou PNG até 5 MB (sugestão de tamanho 1125x600 ou 1200x700); vídeo MP4 até 16 MB; documento (PDF) até 100 MB (desaconselhado, paciente pode ter plano de dados limitado) |
| Corpo | Sim | Até 1024 caracteres; variáveis numeradas ({{1}}, {{2}}...); formatação simples (negrito etc.) |
| Rodapé | Opcional | Até 60 caracteres; texto mais claro e menor; útil para identificar o hospital ou avisar que a conversa não aceita respostas |
| Botões | Opcional | Resposta rápida: até 10; link (acessar site): até 2; ligar para telefone: 1; soma total de 10; a partir do 4º botão tudo vira lista (os 2 primeiros continuam visíveis). Rótulo até 25 caracteres (a Meta ampliou para 40, depende do provedor) |
| Flow | Opcional | Formulário rico dentro do WhatsApp, a explorar no futuro (ex.: autoagendamento) |

Observações:
- Não é recomendado misturar resposta rápida e link dentro de lista.
- Botões específicos de marketing (copiar cupom, "parar promoções") não se aplicam ao caso de uso.
- Link em botão é preferível a link no corpo: reduz risco de golpe, porque a Meta exige aprovação do template.

## 7. O que usar e o que evitar
Usar: identificação clara do hospital; texto curto e sem ação promocional; data, horário e local sem ambiguidade; variáveis com exemplos fictícios; permissão de envio (opt-in) e opção de saída (opt-out).

Evitar:
- Nomes escritos em CAIXA ALTA (vem de sistemas antigos; soa agressivo; vale tratar no SQL).
- Pressão ou ameaça ("sua consulta será cancelada se você não confirmar"): viola política da Meta e pode bloquear o template.
- Promoção misturada com lembrete.
- Variável vaga no início ou no fim, ou variáveis em sequência sem rótulo; excesso de variáveis pode impedir a aprovação.
- Diagnóstico, nome de doença, detalhes cirúrgicos e laudo no corpo (privacidade).
- CPF completo ou número de documento oficial por extenso em mensagem ativa (violação de política; o atendente pode pedir CPF dentro de conversa, mas o sistema não deve enviar).
- Links obscuros, excesso de mídia repetida em cada mensagem do fluxo (consome plano de dados e gera irritação, denúncia).
- Enviar imagem ou documento sem o paciente ter pedido (não há certeza de que o número ainda é da mesma pessoa).
- Orientação de preparo genérica ou que não vem do cadastro do procedimento; as orientações devem ser validadas pela equipe assistencial.

## 8. Pausa, denúncia e banimento
- O paciente pode bloquear ou denunciar a mensagem. Denúncia por "não me inscrevi" pesa mais que bloqueio.
- Muitas denúncias em um template levam a pausa de aproximadamente 24 horas. O gestor pode despausar, mas só 3 vezes: na terceira o template é banido e o número recebe uma sinalização (flag).
- Como os números são regionais, problema em um hospital pode afetar vários.
- Marketing gera mais denúncia; saúde com utilidade costuma manter qualidade de conta alta. Mais importante que o risco de banimento imediato é o custo (9 a 10 vezes).
- Boas práticas: horário comercial, não repetir a mesma mensagem, respeitar opt-out.

## 9. Padrão de nome de template
- Sempre a sigla do hospital primeiro, tudo minúsculo, sem espaço e sem caracteres especiais, usando underline. Exemplo: `hu_ofma_...` (sigla e função).
- Templates genéricos usados pela rede inteira são cadastrados com prefixo `rede_`.
- Todos os templates ficam no mesmo lugar e todos os usuários podem ver os dos outros, por isso o cuidado com exclusão e edição.

## 10. Exercícios e gabaritos do treinamento
| Texto | Resultado / ajuste |
|---|---|
| "Olá, temos novidades incríveis! Sua consulta é [data]. Aproveite e conheça nossos novos serviços." | Marketing (exclamações, "aproveite", divulgação). Reescrever como: "Olá, [nome]. Sua consulta está agendada para [data] às [hora], local [local]. Você poderá comparecer?" com botões Sim/Não. Pôr a frase promocional em variável não resolve (a Meta reclassifica e a fatura sobe). |
| "Sobre sua consulta realizada em [data], como você avalia o atendimento recebido?" | Utilidade se for específico do atendimento (nome, data, especialidade). Melhorar com escala de avaliação em botões/lista (1 a 10) para facilitar a análise. |
| "Conheça nosso novo serviço, entre em contato, saiba mais." | Marketing, não tem como virar utilidade. Se mantiver, retirar exclamação e pôr botão para site/apresentação. |
| "Lembramos sua consulta em [data] [hora]. Conheça também nossos novos serviços." | Marketing; tirar a última frase. Atenção: depois de tirar, a variável fica no fim do texto e é barrada; fechar com uma frase fixa. |
| Template de reagendamento com cabeçalho e botões de confirmar/remarcar | Citado como bom exemplo. |

Quiz (Kahoot) final, respostas: categorias são utilidade, marketing e autenticação; lembrete sem promoção é utilidade; lembrete mais divulgação é marketing; código de uso único é autenticação; pesquisa de consulta realizada em data identificada é utilidade; alerta de saúde pública depende do conteúdo; só mensagem do paciente inicia ou reinicia a janela de 24h; o envio do hospital sozinho não abre janela; para retomar, usar template aprovado com permissão de envio; lembretes ficam na fase "acompanhamento" da jornada; comunicar agendamento com data, hora e local é a fase "confirmação"; revisão de conteúdo, privacidade e operação é da Sede antes do cadastro; se a Meta rejeitar, analisar o motivo e revisar ou solicitar nova análise; variáveis com exemplos fictícios; orientações de preparo cirúrgico são validadas pela equipe assistencial; cabeçalho de texto tem 60 caracteres; JPEG/PNG até 5 MB e vídeo até 16 MB; botão que facilita confirmar ou remarcar é resposta rápida; com cabeçalho e botões, o corpo precisa ficar abaixo do limite (ver `[confirmar]` abaixo).

## 11. Jornada do paciente em seis fases (infinito)
1. Orientação (informação de saúde pública, canal passivo; pode ser serviço).
2. Busca por atendimento (paciente chama; mensagem de serviço).
3. Organização (pedido/marcação de consulta; utilidade se ligada à necessidade do cidadão).
4. Confirmação (agendamento com data, hora, local; quase sempre utilidade).
5. Acompanhamento (lembretes, alterações, cancelamentos).
6. Retorno (convocação para seguimento solicitado pelo médico; utilidade se específico).
O ciclo recomeça. Agendamento automático pelo próprio cidadão não está previsto agora (depende de integração futura).

## 12. LGPD e segurança (perguntas respondidas)
- Os dados ficam em nuvem de governo (Serpro).
- O tráfego no WhatsApp é criptografado ponta a ponta; só as pontas veem o conteúdo: o cidadão e a aplicação cliente (módulo de campanhas, Dialoga, atendente). A Meta não consegue recuperar conteúdo de conversa.
- Receber exame externo enviado pelo paciente é possível pelo Dialoga (anexo), mas é preciso definir o que fazer com o arquivo (por exemplo, o atendente baixar e anexar no AGHU). Foi dito que o contrato cobre exigências de LGPD para dados de saúde `[confirmar texto exato do contrato]`.

## 13. Glossário
- WABA: conta WhatsApp Business (uma única na rede).
- BM (gerenciador de negócios/portfólio): ambiente de gestão na Meta.
- Template (modelo de mensagem): texto pré-aprovado pela Meta, com variáveis e botões.
- Janela de 24h: período em que pode texto livre após resposta do paciente.
- Opt-in / opt-out: consentimento para receber / pedido para parar de receber.
- Transbordo: passar a conversa do fluxo automático para atendimento humano.
- Utilidade, marketing, autenticação, serviço: tipos de mensagem (ver seção 4).

## 14. Pontos a confirmar
- Número de licenças do Dialoga citado como "1020": ambíguo na transcrição.
- Limite do corpo: o instrutor diz 1024 caracteres, mas no quiz o corpo de 1050 "tem que ficar abaixo de 1040" quando há cabeçalho e botões. Não foi esclarecido se há desconto de caracteres; conferir no gerenciador.
- "100 variáveis" no corpo foi dito de forma incerta.
- Rótulo de botão: 25 ou 40 caracteres, depende do provedor.
- Texto exato das cláusulas de LGPD do contrato.
- Se a TI do hospital poderá criar templates por conta própria depois do período inicial (ver 5.1).
