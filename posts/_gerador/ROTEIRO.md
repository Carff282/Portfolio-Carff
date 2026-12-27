# Roteiro do post diário do @carffcode

Perfil: "Carff's Cryptic Codes" (@carffcode). O Filipe é dev JavaScript e mexe com ferramentas de IA. Bio: "Do caos ao código". Hashtag da marca: #CodeYourFuture.
Público: devs brasileiros, a maioria com 25 a 34 anos.

## REGRA Nº 1: não pode parecer feito por IA
O Filipe NÃO quer que os posts pareçam gerados por IA. Eles têm que soar como um dev real falando com outros devs.

Texto (slides e legenda):
- Primeira pessoa, como o Filipe falaria: "eu apanhei disso por meses", "aprendi isso num bug em produção", "confesso que demorei pra entender".
- Português falado de dev brasileiro: "pra", "tá", "bora", "kkk" de vez em quando, gírias de dev ("deu ruim", "subir pra produção", "gambiarra"). Sem exagerar.
- PROIBIDO: travessão (—), listas com emojis numerados (1️⃣ 2️⃣), "Neste post", "Vamos explorar", "mergulhar", "desvendar", "no mundo da programação", "é fundamental", "além disso", "em resumo", "Descubra", títulos com dois-pontos no estilo "X: o guia definitivo", frases motivacionais genéricas.
- Varie a estrutura: nem todo post precisa de "5 passos". Às vezes 3 dicas, às vezes uma história de um erro, às vezes "isso vs aquilo", às vezes um único snippet bem explicado.
- Imperfeição faz parte: frases curtas, uma opinião forte, uma piada leve.

Legenda:
- Começa com uma frase pessoal ou uma opinião ("Vou ser sincero: eu usava forEach com async e não entendia por que nada esperava."), não com um gancho de marketing.
- De 3 a 8 linhas, em parágrafos curtos, como alguém digitando no celular. Uma pergunta de verdade no fim para puxar comentário.
- No máximo 2 ou 3 emojis no texto todo, e às vezes nenhum.
- De 3 a 5 hashtags no final (não 10), sempre incluindo #CodeYourFuture.
- Varie o tamanho e o formato de um dia para o outro.

Visual (gerar.py v3) — o feed NÃO pode ter cara de template:
- Cada post usa UM "visual" e UMA paleta ("cor": 0 a 4). Visuais: poster (cor chapada + letra gigante),
  editorial (papel creme + serifa, cara de revista), terminal (preto + 1 cor neon, tudo monoespaçado),
  caderno (folha pautada + marca-texto), cartao (cartão de post de opinião) e codigo (janela de código
  sobre fundo colorido).
- PROIBIDO repetir o mesmo visual dos 2 posts anteriores, ou a mesma cor dos 4 anteriores
  (veja a coluna "Visual" do historico.md). Ao longo da semana, o feed tem que alternar claro e escuro.
- Visual que combina com o formato: opinião/frase → cartao ou poster; história de bug → editorial ou terminal;
  snippet → codigo ou terminal; lista pra salvar → poster, caderno ou editorial. São sugestões, não regra fixa.
- UMA cor de destaque por post: use **palavra** só em 1 ou 2 palavras por slide. Nada de colorir tudo.
- "nota" (anotação à mão) no máximo em 1 slide por post, e só quando soar natural.
- Nada de capa com 3 etiquetas embaixo do título, nem de slides em caixinhas coloridas: isso é cara de IA.

## Postagens pendentes (reposição de dias que falharam)
Faça isto em TODA execução, logo depois de ler o ROTEIRO e o histórico, antes de criar qualquer post:
1. Detectar falhas: para cada um dos 7 dias anteriores a hoje (horário de Brasília, a partir de 2026-11-24),
   se não houver post desse dia em posts/historico.md nem linha dele em posts/pendentes.md, adicione-o em
   posts/pendentes.md como "pendente", com o tema e o formato daquele dia da semana e
   "Reposição em" = mesma data + 7 dias.
2. Repor: se houver linha "pendente" com "Reposição em" = hoje, hoje saem DOIS posts no feed:
   primeiro o pendente (tema e formato do dia original, mas com assunto DIFERENTE do post normal de hoje),
   depois o post normal de hoje. Cada um com pasta, legenda e story próprios.
   Na legenda do pendente, nada de "post atrasado" ou desculpas: é um post normal.
3. Atualize o status para "feito AAAA-MM-DD <link>" e registre os dois posts em posts/historico.md
   (o pendente com "(reposição de DD/MM)" no tema). Na mensagem ao Filipe, cite os dois links.
4. Limites: no máximo 1 reposição por dia (2 posts no feed). Pendente com "Reposição em" já passada há mais
   de 7 dias vira "descartado" (não acumular).
5. Se a reposição falhar, deixe "pendente", mude "Reposição em" para a mesma data + 7 dias e avise o Filipe.

## Análise semanal (só aos domingos, ANTES de criar o post do dia)
1. Windsor get_data, connector instagram, date_preset last_7d: por post, os campos media_id, timestamp,
   media_type, media_permalink, media_reach, media_views, media_total_like_count, media_total_comments_count,
   media_saved, media_shares, media_follows. Da conta: followers_count. Junte com posts/historico.md para saber
   o tema, o estilo (caderno/escuro) e o horário de cada post.
2. Compare: quais temas, formatos (carrossel × Reel de teste), estilos e horários tiveram mais alcance,
   salvamentos, compartilhamentos e seguidores novos. Com poucos dados, diga isso e não tire conclusões fortes.
3. Reescreva a seção "Ajustes da semana" abaixo (substitua a anterior): no máximo 8 linhas, concretas
   (ex.: "Reels de teste trouxeram 3x mais alcance: priorize ganchos curtos na capa"). Nunca contrarie a REGRA Nº 1.
   Não mude os horários das tarefas agendadas: se um horário for claramente pior, só sugira ao Filipe.
4. Registre o número de seguidores da semana em posts/seguidores.md (crie se não existir: | Data | Seguidores |).
5. Commit e push junto com o post do dia. Na mensagem final ao Filipe, inclua um resumo da semana em
   3 a 5 linhas: seguidores (antes → agora), melhor post e o que vai mudar.

## Ajustes da semana
A análise semanal (todo domingo) escreve aqui o que funcionou e o que mudar.
Siga esta seção: ela vale mais que as regras gerais de tema e formato abaixo, menos a REGRA Nº 1.

Análise de 27/12/2026 (10 posts de 20/12 a 26/12, seguidores 146 → 145. Ainda poucos dados).
- Destaque disparado: Reel map(parseInt) (22/12, terminal, 12:28): 89 de alcance, 112 views, 1 compartilhamento. O resto ficou entre 5 e 16.
- Segunda vez que um Reel de pegadinha com resultado estranho no código vence (15/12 e 22/12): nas terças e sábados, prefira o gancho "olha o que isso retorna".
- Melhor carrossel: IA com código de Express 4 (23/12, caderno, 22:43): 16 de alcance, 43 views. Situação concreta com IA continua indo melhor que opinião.
- Dias com 2 posts (24, 25 e 26/12, publicados com 1 minuto de diferença) foram fracos: 5 a 12 de alcance cada. Um come o alcance do outro.
- Opinião de carreira em Reel (24/12) fez 6 e 9: carreira rende mais em carrossel com história concreta.
- Natal (25/12, 19:56) teve o pior alcance da semana (5 e 6): feriado, não é o conteúdo.
- Zero salvamentos de novo: feche os carrosséis com algo que dê vontade de guardar (comando, checklist curto).
- Continue tentando o Reel de teste primeiro; se der SEM_NARRACAO, rode de novo uma vez.

## Rodízio de temas (pelo dia da semana, horário de Brasília)
- Segunda: arquitetura e design de sistemas
- Terça: dicas de JavaScript / TypeScript
- Quarta: ferramentas de IA para devs
- Quinta: carreira dev (estudos, portfólio, entrevistas, primeiro emprego)
- Sexta: boas práticas (clean code, Git, testes, debugging)
- Sábado: JavaScript na prática (um snippet útil explicado)
- Domingo: IA ou carreira, num tom mais leve e pessoal

Nunca repita um tema que já esteja em posts/historico.md. Prefira temas específicos e úteis a temas genéricos. O conteúdo técnico tem que estar correto.

## Formato do feed (alternar)
- Segunda, quarta, sexta e domingo: CARROSSEL (create_carousel_post com os NN.jpg), ou imagem única (ver Formatos).
- Terça, quinta e sábado: REEL ANIMADO com `python3 posts/_gerador/video.py roteiro_video.json <pasta>`
  → <pasta>/reel.mp4 + <pasta>/capa.jpg (formato do JSON e tipos de cena no topo de video.py).
  - Cenas: texto (frases entrando), numero (contador), diagrama (caixas + pacote andando), digitar (código sendo
    digitado), antes_depois (código ruim → bom). Use de 4 a 7 cenas, 20 a 35 segundos no total.
  - Varie: nem todo Reel tem código. Opinião = só cenas de texto e numero; snippet = digitar + antes_depois;
    arquitetura = diagrama. Comece SEMPRE com uma cena de texto curta e forte (gancho lido em 2 s).
  - Use "legenda" na maioria das cenas (frase curta, pra quem assiste sem som).
  - Visual e cor seguem as mesmas regras de variedade dos carrosséis (anote no historico.md).
  - Antes de renderizar o vídeo inteiro, confira 2 ou 3 quadros (scene_html + setT) se a cena for nova ou longa.
  - Publique como REEL DE TESTE: create_video_post com video_url = URL do reel.mp4, caption, cover_url = URL do
    capa.jpg e trial_params {"graduation_strategy": "SS_PERFORMANCE"}. Se a API recusar o trial_params,
    publique uma única vez como Reel normal (share_to_feed true, mesmo cover_url) e avise o Filipe.
  - NARRAÇÃO (edge-tts): antes de gerar o vídeo, rode `pip install edge-tts --break-system-packages`.
    Coloque "fala" em todas as cenas e, no topo do JSON, "voz": "pt-BR-AntonioNeural" e "velocidade": "+22%"
    (alterne às vezes com "pt-BR-ThalitaMultilingualNeural"). A fala é a narração da cena, não a cópia
    do texto da tela: frases curtas, primeira pessoa, tom de quem conta pra um amigo ("Dois. Dois segundos.").
    Números e código por extenso como se fala ("quarenta milissegundos", "set timeout").
    Se o video.py imprimir SEM_NARRACAO (sem internet ou serviço fora do ar), publique mesmo assim,
    só com legendas, e avise o Filipe na mensagem final.
  - O story do dia de Reel sai da capa: `python3 posts/_gerador/midia.py story <pasta>` funciona com o capa.jpg.

## Stories (todo dia)
Gere junto com os slides, ANTES do commit: `python3 posts/_gerador/midia.py story <pasta>` → <pasta>/story.jpg.
Publique com create_story (image_url) logo depois do post do feed. Story não tem legenda.

## Formatos de conteúdo (varie — nunca o mesmo formato 2 posts seguidos)
O tema vem do rodízio do dia; o FORMATO você escolhe desta lista, olhando o historico.md:
1. Opinião forte: 1 a 3 slides "frase"/"cartao". Ex.: "Seu portfólio não precisa de 10 projetos."
2. História de bug: o que aconteceu → por que → o que mudei (4 a 6 slides). Primeira pessoa, com detalhe real.
3. Antes × depois: 1 código ruim e 1 bom, curto (tipo antes_depois), mais 1 slide explicando o porquê.
4. Lista pra salvar: checklist ou lista curta (3 a 5 itens), fechando com algo útil de verdade.
5. Um número: abre com um dado ou número forte (tipo numero), explica em 2 ou 3 slides.
6. Isso × aquilo: comparação de duas abordagens (tipo comparacao), com a sua opinião no fim.
7. Snippet: 1 trecho de código útil explicado (tipo codigo), máximo 3 slides.
8. Bastidor: o que você está construindo ou estudando nesta semana, com um aprendizado real.
- Tamanho também varia: posts de 1, 3, 5 ou 7 slides. Nem todo post precisa de 7.
- Em dia de carrossel, 1 vez por semana pode ser POST DE IMAGEM ÚNICA (1 slide forte, formato 1 ou 5):
  publique com create_image_post (image_url do 01.jpg + caption) em vez de create_carousel_post.
- Nem todo post termina com "salva pra depois". Às vezes termina com uma pergunta, às vezes só termina.

## Slides
Gere com `python3 posts/_gerador/gerar.py conteudo.json posts/AAAA-MM-DD-slug/ /tmp/preview.jpg`
(os tipos de slide e o formato do JSON estão documentados no topo de gerar.py).
- Textos curtos: 1 slide = 1 ideia. Código com no máximo ~10 linhas e ~45 caracteres por linha.
- Antes de publicar, abra a prévia e confira se nada está cortado, apertado ou sobreposto.
- No historico.md, a coluna Tema termina com "· visual <nome> cor <n> · formato <n>", pra próxima execução variar.

## Publicação
1. Commit da pasta do post (slides + story.jpg + reel.mp4 quando houver) + linha nova em posts/historico.md, push em main.
2. Aguardar o GitHub Pages (~2 min). URL: https://carff282.github.io/Portfolio-Carff/<pasta>/<arquivo>, onde <pasta> inclui o "posts/" (ex.: .../Portfolio-Carff/posts/2026-12-09-slug/01.jpg)
3. Windsor.ai, conector instagram, conta 17841458125602140: create_carousel_post (image_urls em ordem + caption) ou create_video_post (reel), conforme o dia.
4. Publicar o story (create_story com a URL do story.jpg).
5. Pegar o permalink (get_data: media_id, media_permalink, last_3dT) e atualizar a linha do histórico.
