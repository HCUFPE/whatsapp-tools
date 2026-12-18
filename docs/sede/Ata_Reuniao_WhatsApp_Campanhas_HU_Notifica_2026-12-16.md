# Ata e Transcrição Estruturada — Alinhamento WhatsApp, Módulo de Campanhas e HU Notifica

- **Data:** 16/12/2026
- **Participantes identificados na transcrição:**
  - Alexander Timote Ferreira
  - BASIS - Caian Dias Diniz
  - BASIS - Gabriel Lira Guimarães
  - Evanilto Mattos De Barros
  - Falante 1 (`@1`)
  - G4F - Rafael Seabra de Melo Braga
  - Ingrid Ferreira Santos
  - Regina Dulce Da Silva Barbosa Noleto
- **Outros nomes citados:** Cláudia, Tiago
- **Cobertura do registro:** Trecho inicial (`00:03` – `00:32`) e trecho final (`01:02:15` – `01:05:46`). *(Há um intervalo sem transcrição entre `00:32` e `01:02:15` no material original.)*

---

## 1. Resumo Executivo

A reunião abordou regras de envio e boas práticas no uso atual do **Módulo de Campanhas do Serpro** para disparos via WhatsApp, além de evoluções previstas para a segunda fase da implantação com o sistema **HU Notifica** (em desenvolvimento pela BASIS). Foram discutidos a deduplicação de destinatários, a inclusão do número de prontuário nas métricas, a filtragem por consentimento nas *queries* e o papel do HU Notifica na automação dos envios.

---

## 2. Principais Tópicos Discutidos

1. **Deduplicação e Boas Práticas da Meta (Módulo de Campanhas - Serpro)**
   - O módulo de campanhas do Serpro não aceita o mesmo número de telefone duplicado em uma campanha. Caso um paciente possua dois atendimentos vinculados ao mesmo número, a mensagem é enviada apenas uma vez.
   - Reforçou-se a recomendação de boas práticas da Meta de não enviar a mesma mensagem repetidamente ao mesmo usuário, evitando que o destinatário marque o contato como spam e prejudique a reputação do número.

2. **Número de Prontuário nas Métricas**
   - Foi trazida uma dúvida (atribuída a Cláudia) sobre a possibilidade de incluir o número do prontuário na visualização de métricas.
   - Como o módulo de campanhas do Serpro não permite customização pela equipe, avaliou-se a viabilidade no **HU Notifica**.
   - **Gabriel (BASIS)** informou que é possível adicionar o campo na API. **Falante 1** esclareceu que o dado é necessário nas métricas (e não na notificação ao paciente), pois atualmente aparecem apenas os telefones, e o prontuário facilitará a localização do paciente no AGHU. Gabriel ficou de verificar a viabilidade técnica.

3. **Filtro de Consentimento nas *Queries***
   - Registrou-se o lembrete (atribuído a Tiago) de atualizar as *queries* para filtrar pelo consentimento dos pacientes assim que esse campo estiver disponível em produção.

4. **O que é o HU Notifica (Fase 2 da Implantação)**
   - Em resposta à dúvida de **Evanilto**, **Falante 1** explicou que o **HU Notifica** é o sistema em desenvolvimento pela equipe da BASIS para a segunda fase da implantação do WhatsApp.
   - O objetivo é substituir o fluxo manual atual (extração de planilha, criação de campanhas no módulo do Serpro e execução de *scripts* pela TI), conectando-se diretamente ao AGHU para cadastro de regras/templates e disparo automático das mensagens.

---

## 3. Ações e Próximos Passos

| Ação | Responsável | Contexto |
| --- | --- | --- |
| Verificar a inclusão do número de prontuário na API / métricas do HU Notifica | BASIS - Gabriel Lira Guimarães | Facilitar a busca de pacientes no AGHU a partir dos relatórios de métricas |
| Atualizar as *queries* para aplicar o filtro de consentimento | Equipe técnica (lembrete de Tiago) | Executar assim que o campo de consentimento entrar em produção |
| Dar continuidade aos esclarecimentos operacionais e técnicos | Todos | Seguir pelo canal/espaço de tira-dúvidas |

---

## 4. Transcrição Estruturada

> **Nota:** Pequenos ruídos de reconhecimento automático de voz (ASR) e termos técnicos transcritos foneticamente foram mantidos com esclarecimentos entre colchetes (`[...]`) quando evidente pelo contexto.

### Trecho 1 — Módulo de Campanhas (Serpro) e Boas Práticas (`00:03` – `00:32`)

- **00:03 — BASIS - Gabriel Lira Guimarães:** Ou o envio ou o disparo.
- **00:04 — Ingrid Ferreira Santos:** *(trecho curto em inglês / ruído de transcrição: "You have a.")*
- **00:06 — Falante 1:** É, isso é no módulo de campanhas do Serpro, que quando você cria uma campanha, ele não aceita o número duas vezes, não é? Então, por exemplo, se ele tiver dois atendimentos, é um número só. Então ele não vai mandar essa mensagem duas vezes para aquela mesma pessoa, entendeu?
- **00:06 – 00:22 — Ingrid Ferreira Santos:** *(fragmentos com ruído de transcrição)* ... Então, por ora, que acessar alguma coisa... A do e-mail.
- **00:26 — Falante 1:** O que eu tinha comentado da Meta são questões de boas práticas, né? De você não ficar mandando a mesma mensagem para o mesmo usuário porque tem perigo dele achar que é um spam e ele começar a denunciar. Aí isso é problema para o número, né?
- **00:32 — Ingrid Ferreira Santos:** Assim, eu poderia falar muito, só que ainda não sei exatamente as coisas, e aí a gente precisa definir muito isso, mas antes disso você precisa...

---

*(Intervalo sem transcrição no registro original entre `00:32` e `01:02:15`)*

---

### Trecho 2 — Métricas com Prontuário, Consentimento e HU Notifica (`01:02:15` – `01:05:46`)

- **01:02:15 — Regina Dulce Da Silva Barbosa Noleto:** Então tá bom.
- **01:02:16 — Falante 1:** Okay.
- **01:02:17 – 01:02:20 — Regina Dulce Da Silva Barbosa Noleto:** Obrigada. *(ruído de transcrição em seguida)*
- **01:02:25 – 01:02:41 — Falante 1:** A Cláudia perguntou aqui se poderia ter o prontuário. É, então não sei porque aqui no módulo de campanhas não tem como, que a gente não mexe nele, né? Aí teria que ver no HU Notifica lá se a gente consegue. É possível, né, Gabriel, a gente ter na métrica o número do prontuário?
- **01:02:50 – 01:03:01 — BASIS - Gabriel Lira Guimarães:** Sim, a gente pode conseguir adicionar isso na API, tá? Eu não sei se faria sentido usar isso numa notificação, né, ou apenas para um usuário final.
- **01:03:01 — Falante 1:** É, não, não na notificação; isso é para métrica. Como ela mostrou aí, você viu que mostra um monte de dados, um monte de número e tem só o telefone, né? Aí se pudesse ter nas métricas ali um dado a mais, que seria o prontuário, porque aí...
- **01:03:03 – 01:03:09 — BASIS - Gabriel Lira Guimarães:** *(ruído de transcrição)*
- **01:03:20 — Falante 1:** ...entendo que eles vão achar ele mais facilmente lá no AGHU *[transcrito como "JHU"]*.
- **01:03:25 – 01:03:30 — BASIS - Gabriel Lira Guimarães:** Entendi, eu posso dar uma olhadinha, tá? Vamos ver, pra tirar essa dúvida.
- **01:03:35 — Evanilto Mattos De Barros:** E está puxado esse negócio de coisa para resolver, deixa eu ver aqui.
- **01:03:36 – 01:03:40 — Falante 1:** Isso, o Tiago lembrou aqui de atualizar as *queries* para a gente filtrar o consentimento. Assim que tiver em produção esse campo, aí a gente vai fazer esse filtro.
- **01:03:56 — Evanilto Mattos De Barros:** *(chamando)* André.
- **01:03:57 — Falante 1:** Sim.
- **01:03:58 — Evanilto Mattos De Barros:** Rapidinho: você falou em HU Notifica *[transcrito como "HU no que fica"]*... o que seria ele?
- **01:04:06 – 01:04:53 — Falante 1:** O HU Notifica, que é esse que o Gabriel, o pessoal da BASIS *[transcrito como "base"]* está desenvolvendo, ele vai ser a segunda fase dessa implantação do WhatsApp, que vai facilitar porque não vai ser mais necessário utilizar o módulo de campanhas do Serpro *[transcrito como "cérebro"]* e baixar a planilha, enviar, criar campanha. Vai facilitar essa parte, porque a ideia é que o HU Notifica vai pegar direto do AGHU *[transcrito como "HU"]*. A gente cadastra — vai ter uma área onde a gente cadastra o que a gente quer com os templates e tal — e aí, uma vez que a gente iniciar ali, ele vai automaticamente enviar essas mensagens, entendeu? É um sistema que está em desenvolvimento e aí vai facilitar bastante a vida do pessoal da TI, que não vai precisar desse trabalho com os *scripts*, com as campanhas e tal.
- **01:05:00 – 01:05:05 — Evanilto Mattos De Barros:** Valeu, obrigado.
- **01:05:09 – 01:05:40 — Falante 1:** Mais alguém, pessoal? Bom, então acho que é isso. Obrigado, pessoal. Foi bem rico aqui, né, as informações, as ideias; ajudou aí. Vamos em frente e a gente segue lá no tira-dúvidas para futuros esclarecimentos, beleza? Obrigado aí, Gabriel. Obrigado a todo mundo, boa tarde.
- **01:05:43 — BASIS - Caian Dias Diniz:** Obrigado *[transcrito como "Thanks"]*, pessoal.
- **01:05:44 — Evanilto Mattos De Barros:** Okay.
- **01:05:44 — BASIS - Gabriel Lira Guimarães:** *(despedida / ruído de transcrição)*
- **01:05:45 — Regina Dulce Da Silva Barbosa Noleto:** Boa tarde.
- **01:05:45 — G4F - Rafael Seabra de Melo Braga:** Boa tarde, pessoal, abraço.
- **01:05:46 — Alexander Timote Ferreira:** Boa tarde, pessoal.
