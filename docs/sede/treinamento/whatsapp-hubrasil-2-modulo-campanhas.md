# Treinamento 2: Módulo de Campanhas (HU Brasil)

> Fonte: gravação "Treinamento HU Brasil - Módulo de Campanhas" (transcrição .vtt, 1h35).
> Data: 08/10/2026 (consta no nome do arquivo). Condução: Serpro, com apoio da TI da Sede.
> Série: arquivo 2 de 4 (1: templates, 3: Dialoga, 4: tira-dúvidas). Arquivos irmãos em `projetos/whatsapp/whatsapp-hubrasil-*.md`.
> Estado: resumo organizado pela IA a partir de transcrição automática. Itens duvidosos marcados com `[confirmar]` e listados no fim.

## 1. Resumo em 10 linhas
1. O módulo de campanhas é uma ferramenta do Serpro para disparo em lote de mensagens de template, a partir de um arquivo CSV de destinatários.
2. É a solução temporária (fase 1) até a ferramenta automática de envio (fase 2) ficar pronta, prevista até o fim de 2026.
3. O disparo é feito pela TI local, não pelos atendentes. A área de negócio deve validar a planilha antes do envio.
4. O módulo fica vinculado a um número de telefone da WABA e é habilitado por pedido ao Serpro.
5. Cada campanha tem: dados gerais, etapas (templates e botões), destinatários, execução e métricas.
6. O paciente responde por botão; as respostas ficam registradas nas estatísticas da campanha. Resposta que exige conversa vai para o Dialoga.
7. Clicar em "confirmo" não atualiza o AGHU, e não resposta não cancela nada: a equipe registra no sistema.
8. A mensagem de template tem vida útil de cerca de 48 horas; não adianta deixar campanha aberta por semanas.
9. Para o mesmo paciente com outra consulta, criar nova campanha (ou clonar e trocar a base).
10. Cuidado com permissões: todos os hospitais compartilham a mesma WABA.

## 2. Para que serve e onde se encaixa
Fluxo da fase 1:
1. TI local roda consulta no banco AGHU (consultas, exames e cirurgias futuros) e gera arquivo CSV no formato do template.
2. Área de negócio valida a planilha.
3. TI carrega o arquivo no módulo de campanhas (Serpro) e dispara.
4. Paciente recebe a mensagem pelo número regional.
5. Resposta por botão fica nas estatísticas; pedido de atendimento humano transborda para o Dialoga, na fila do hospital.

Planejamento de uma campanha (feito pelo hospital junto com a Sede): objetivo de negócio, público, se é utilidade ou marketing, destino das respostas, responsável pela análise dos resultados.

Casos de uso da primeira leva de configuração (não são um limite de uso: o escopo contratado continua sendo consultas, exames, cirurgias e auditorias; estes são os exemplos que a HU Brasil elencou para o Serpro configurar e demonstrar primeiro, e o instrutor mostrou campanhas montadas a partir deles):
- Exames laboratoriais pré-operatórios: confirmar comparecimento e lembrar data, local, bloco e andar.
- Consulta pré-operatória: data, horário, local e preparo validado pela equipe do hospital.
- Remanejamento: comunicar mudança (de bloco ou de data) e pedir nova confirmação, mesmo que o paciente já tivesse confirmado antes.
- Exemplo "exótico" usado só para ilustrar marketing: campanha educativa de vacinação de gripe para idosos (não faz parte do escopo inicial).

Tipos de template usados: utilidade e marketing (autenticação descartada). Ver arquivo 1 para as regras.

## 3. Ambientes e habilitação
- Há dois ambientes: o gerenciador de negócios da Meta (WhatsApp Manager, onde se criam e aprovam templates, biblioteca de modelos, etc.) e o ambiente do Serpro, onde se cria a campanha. Templates simples podem ser criados no ambiente do Serpro; templates complexos são mais seguros de criar direto na Meta (a interface da Meta muda sempre; por exemplo, a opção "parar promoções" sumiu dos templates de marketing porque só vale para conta comercial, e a WABA aqui é de governo).
- Endereço do módulo de campanhas (ambiente de gestão do Serpro): https://gestao.whatsapp.serpro.gov.br/
- Para habilitar o módulo de campanhas num número: pedir por e-mail à caixa da plataforma WhatsApp Business do Serpro, que habilita por WABA (o endereço foi dito em áudio com baixa qualidade, `[confirmar endereço]`). A habilitação é controlada por causa da LGPD: quem tem acesso ao módulo enxerga cliques e até mensagens que o paciente digitar.
- As credenciais de cada número (client ID, phone number ID e secret) ficam com a Sede. O módulo aparece no menu (ícone de megafone) depois de habilitado.
- No início da sessão, foi dito que cada pessoa vê a "aba" da sua região.

## 4. Passo a passo para criar uma campanha
1. Criar nova campanha: nome, descrição (útil para rastreabilidade), data de início e data final.
   - Dica: usar data de início futura (alguns dias) para evitar disparo acidental enquanto configura.
   - Nome: incluir a sigla do hospital primeiro, para identificar de qual hospital é.
2. Parâmetros: listar as variáveis do template na ordem em que aparecem no corpo (1, 2, 3...). Em botão de URL estática não há parâmetro; em botão de resposta rápida o texto e o rótulo são o mesmo.
3. Etapas: criar uma etapa por template (mensagem), escolher o template e vincular cada variável. Marcar uma etapa como primeira mensagem. Em cada botão de resposta rápida, definir o que acontece: ir para outra etapa, fim de fluxo, transbordo para o Dialoga ou marcar como conversão.
   - "Conversão" é um status das estatísticas que marca o resultado de negócio esperado (por exemplo, confirmou presença).
4. Visualizar fluxo: tela gráfica para conferir se as ligações entre etapas estão corretas.
5. Destinatários: três formas. (a) Cadastro manual (telefone com DDI 55 e só números; texto e datas por extenso, como definido). (b) Importar CSV (o módulo mostra o cabeçalho exigido: primeira coluna telefone obrigatório e depois as variáveis na ordem de uso). (c) Exportar destinatários para reaproveitar. Arquivo em CSV UTF-8, com textos entre aspas.
6. Ativar ou executar:
   - Ativar: agenda a campanha para a data e hora configuradas. O sistema envia no horário.
   - Executar campanha: dispara na hora (normalmente para teste).
   - Reexecutar: depois de uma execução, só envia para destinatários que ainda não receberam a mensagem inicial.
   - Cancelar: interrompe campanha em execução. Finalizar: encerra normalmente. Excluir: só enquanto estiver em rascunho (para manter histórico de relatórios, evitar excluir).
7. Métricas e relatórios: envio, entrega, resposta, engajamento, conversão, quem não recebeu (para tratar telefone ou cadastro), quem respondeu o quê. Os relatórios exportam em CSV.

### 4.1 Uploads de manutenção e exclusão
- Upload de manutenção: inclui novos destinatários ou atualiza dados quando o telefone já existe na base.
- Upload de exclusão: remove da base as linhas cujo telefone estiver na lista (basta enviar os telefones). Serve, por exemplo, para retirar quem confirmou por outro canal ou quem pediu para não receber mais mensagens.
- Há ainda a função de clonar campanha (a clonagem ignora o status de envio, então a campanha pode ser reenviada) e o recurso de apagar a base antiga e carregar a nova (usado por clientes que repetem a campanha todo mês).

## 5. Regras de comportamento que mais pegam
- Janela de resposta: depois do envio, o usuário tem cerca de 48 horas de engajamento real. Campanha deve ser executada dentro dessa lógica, não deixada aberta indefinidamente.
- Horário: enviar em horário comercial; evitar noite e madrugada.
- Repetição: reenviar a mesma mensagem para quem não respondeu, vez após vez, degrada o engajamento e termina em bloqueios. Se precisar reforçar, mudar o texto.
- Mesma pessoa, duas consultas: se o mesmo número aparecer duas vezes na mesma campanha, as variáveis se sobrescrevem. Mande uma campanha por procedimento, ou clone e use outra base. Para dois procedimentos no mesmo dia, uma opção discutida é criar um template específico para quem tem dois procedimentos (campanha "híbrida"); a TI pode extrair os repetidos em outra planilha e enviar mais tarde. Não está resolvido (ver arquivo 4).
- Dois botões iguais em campanhas diferentes: se clonar uma campanha e o mesmo botão apontar para outro fluxo, as duas campanhas esperam o mesmo botão e podem se confundir; evite clonagens simultâneas para o mesmo público.
- Botão de resposta rápida só pode ser clicado uma vez; botões de URL e ligação podem ser usados mais de uma vez. Prever comportamentos fora do padrão (paciente rola a tela e clica em outro botão, ou digita texto).
- A confirmação no WhatsApp não prova comparecimento. Pode ser preciso registrar no sistema se o paciente compareceu.
- Uma negativa ("não poderei comparecer") não cancela sozinha o agendamento: transborda para humano, que trata e registra no AGHU. Não resposta também não deve ser tratada como cancelamento; pode ser feita segunda leva de mensagens, por regra de negócio de cada hospital ou da Sede.
- Janela de 24h: depois que o paciente clicou, abre-se janela e o atendente pode escrever texto livre (mais barato). Se a janela fechar e a pendência continuar, o atendente precisa mandar um template de retomada (que deve estar pré-aprovado).

## 6. Exemplo de fluxo mostrado (confirmação de exame com consentimento)
1. Mensagem de consentimento (pode ter logo do hospital no cabeçalho, ajuda o paciente a reconhecer o hospital): botões "concordo", "não concordo" e "não sou eu".
2. Se concorda, vai para a mensagem de confirmação do exame: botões "eu confirmo" e "falar com [hospital]".
3. "Eu confirmo": mensagem de presença confirmada com telefone para dúvidas, e fim de fluxo (marcado como conversão).
4. "Falar com [hospital]": transbordo para o departamento do hospital no Dialoga.
5. "Não concordo" ou "não sou eu": mensagem de agradecimento e fim de fluxo. Esses números podem ser exportados e depois excluídos da base com o upload de exclusão.
- O consentimento não fica guardado pela Meta. A Sede está incluindo um campo no AGHU para guardar o opt-in, de modo que quem não consentiu não saia na extração.
- Boa prática: manter uma campanha de exemplo por hospital, já configurada (as logos e links já estão gerados); a hipótese é que os hospitais clonem e só troquem o CSV.
- Exemplo de métricas: 4 destinatários, 12 mensagens entregues, 8 respostas, engajamento 100% (cenário de teste; no mundo real o funil afunila).

## 7. Padronização e responsabilidades
- Todos os hospitais têm permissão sobre os mesmos templates e campanhas. Pedir cuidado para não excluir nem editar o que não é do seu hospital.
- Nome de campanha e de template começam pela sigla do hospital; templates da rede usam `rede_`.
- A Sede tenta deixar templates e campanhas pré-configurados para o hospital só clonar e anexar o CSV.
- O módulo de campanhas não faz parte do escopo definitivo: ele existe para dar vazão rápida. A fase 2 usará eventos (por exemplo, 48 horas antes da consulta) e poderá ligar o clique no botão direto ao sistema.
- Escopo contratual: consultas, exames, cirurgias (e percentual de ouvidoria). Qualquer outro cenário (RH, campanha interna) está fora da volumetria contratada.
- QR Code: cada número de telefone pode gerar QR Code que abre o WhatsApp com mensagem inicial, útil para divulgar o canal no site do hospital e, se configurado, cair no departamento certo do Dialoga.

## 8. Glossário
- Campanha: conjunto de etapas (templates), base de destinatários e agendamento.
- Etapa: um template dentro do fluxo, com seus botões e destinos.
- Conversão: resposta que atinge o objetivo de negócio.
- Transbordo: encaminhar a conversa do bot para atendimento humano no Dialoga.
- Rascunho: campanha ainda não ativada; só nesse estado pode excluir.
- Upload de manutenção / de exclusão: ver seção 4.1.

## 9. Pontos a confirmar
- Endereço de e-mail da caixa do Serpro para habilitar o módulo (áudio ruim).
- Formato exato do nome da campanha (foi dito algo como "sem underline", em fala confusa).
- Como a TI vai devolver ao negócio a lista de quem confirmou e quem não respondeu, e quem registra no AGHU (foi dito que o fluxo deve ser definido com a área de negócio de cada hospital).
- Tratamento de pacientes com várias consultas no mesmo dia (ver arquivo 4).
