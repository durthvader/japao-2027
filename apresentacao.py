"""Textos da viagem atual para o site; os registros de origem ficam preservados."""
import copy
import re


TROCAS = [
    # Revisões de apresentação; preservar a fonte extraída e os comprovantes.
    ("Quatro andares e 10.000 m², quase tudo no escuro e sem percurso fixo. O CARRINHO NÃO ENTRA: fica preso a uma barra no guarda-volumes gratuito, logo depois da entrada — com bebê é canguru do começo ao fim. Duas salas têm regra própria: a das bolhas molha de verdade (poncho por ¥300 na porta) e o Athletics Forest só aceita tênis, nada de sandália ou salto, com par emprestado para quem chegar calçado errado. Armário gratuito para casaco e bolsa, banheiro na entrada e no andar do meio, café e loja dentro.", "Quatro andares e 10.000 m², com salas escuras e percurso livre. Deixar o carrinho no guarda-volumes gratuito e usar canguru. A sala das bolhas molha; poncho por ¥300 na entrada. Athletics Forest exige tênis; consultar o empréstimo. Há armário, banheiros na entrada e no andar do meio, café e loja."),
    ("⚠ NÃO é o lugar fácil que parece. O calçadão da beira do rio fica ABAIXO do muro de contenção, e em vários pontos só se desce por escada — as rampas ficam junto às pontes, então vale entrar por uma delas em vez de tentar o acesso mais próximo. E numa sexta de fim de tarde em florada é um dos hanami mais cheios de Tokyo, com lona e barraca estreitando o caminho: com carrinho, este é o trecho MAIS LENTO do dia, não o mais fácil. O lugar realmente tranquilo para o carrinho é o Skytree, mais tarde.", "Usar rampas junto às pontes para descer ao calçadão abaixo do muro de contenção. Na sexta de florada, barracas e piqueniques podem estreitar a passagem com carrinhos."),
    ("A linha é direta, sem nenhuma baldeação com mala e carrinho — essa parte é fácil. O difícil é achar a entrada: a catraca da Toei Shinjuku fica na 京王新線口 (Keio New Line Gate), do OUTRO LADO da avenida Koshu-kaido em relação ao terminal Busta. São 7 a 10 min a pé, 15 com carrinho, e existe rota com elevador, mas não é a óbvia — vale procurar a placa antes de descer. Em Ojima, o elevador é na SAÍDA A4, e há banheiro acessível ainda dentro das catracas. Do A4 até a hospedagem são 199 m.", "Da Busta, atravessar a Koshu-kaido até a catraca 京王新線口 (Keio New Line Gate). Reservar 15 min com carrinhos para o percurso de 7 a 10 min e procurar elevadores. Em Ojima, usar A4; há banheiro acessível dentro das catracas e a hospedagem fica a 199 m."),
    ("1.001 estátuas de Kannon em fila dentro de um salão de 120 m, o prédio de madeira mais comprido do Japão. ⚠ ATENÇÃO AO HORÁRIO: de 16 de novembro a 31 de março o templo fecha às 16:00, com última entrada 15:30 — uma hora antes do horário de verão que aparece na maioria dos guias. Visitar antes da última entrada. O check-in já ocorreu em 18/03. Fotografar dentro do salão é proibido. Piso de madeira, sapato na mão, e o carrinho fica na entrada.", "1.001 estátuas de Kannon em um salão de madeira de 120 m. De 16 de novembro a 31 de março, o templo fecha às 16:00, com última entrada às 15:30. Visitar antes desse horário. Fotografar dentro do salão é proibido. Tirar os sapatos e deixar o carrinho na entrada."),
    ("⚠ NÃO TEM ELEVADOR. A estação da beira do lago tem 64 DEGRAUS e a estação do meio, Fujimidai, tem outros 112 — o próprio teleférico avisa que circular de cadeira de rodas ali é difícil. O que é plano é o TOPO: lá em cima existe um corredor panorâmico sem degraus entre os mirantes. Ou seja, o contrário do que parece: sofre-se na subida e na descida, não na vista. Com três bebês, o jeito é canguru e carrinho dobrado nos dois embarques.", "O acesso tem 64 degraus na estação do lago e 112 em Fujimidai, sem elevador. No topo, um corredor panorâmico sem degraus liga os mirantes. Planejar cangurus e o transporte dos carrinhos dobrados nos dois embarques."),
    ("⚠ 398 DEGRAUS até o pagode, sem elevador nem escada rolante — não é rota acessível. Existe uma rampa em ziguezague ao lado da escada, mal sinalizada, que sobe em 15 a 20 min empurrando carrinho. E mesmo pela rampa, o deque de onde sai a foto clássica, acima do pagode, ainda tem degraus. Porta a porta são umas 2h, não 1h30. Com três bebês: ou um adulto por bebê no canguru pela escada, ou o grupo inteiro pela rampa, mais devagar.", "O pagode tem acesso por 398 degraus, sem elevador. A rampa lateral exige 15 a 20 min de subida; o deque ainda tem degraus. Reservar cerca de 2h, em vez de 1h30, e usar canguru ou avaliar o esforço de empurrar os carrinhos."),
    ("⚠ AQUI SE ANDA DESCALÇO E COM ÁGUA NA ALTURA DO JOELHO. O carrinho NÃO entra — fica preso do lado de fora, em estacionamento próprio com cabo de aço. Bebê entra no canguru, e isso é permitido. Levem calça que enrole até o joelho, ou peguem a BERMUDA EMPRESTADA de graça na entrada, que vai do XS ao 6L. Os armários pequenos são gratuitos (23×34×37 cm), mas não engolem mala.", "Visita descalço, com água até o joelho. Deixar carrinhos no estacionamento com cabo de aço e usar canguru. Levar calça que enrole ou consultar bermuda gratuita XS a 6L. Armários de 23×34×37 cm; guardar malas maiores na área indicada."),
    ("O Solamachi tem 300 lojas e restaurantes na base da torre — resolve o jantar do grupo sem sair do prédio, com casas que sentam 13 pessoas.\n⚠ Os dois horários do mesmo prédio pegam gente de surpresa: as LOJAS fecham às 21:00 e os RESTAURANTES às 23:00. Quem jantar às 19:00 e deixar a compra de presente para as 21:30 encontra a loja fechada. Comprem antes de sentar.", "Solamachi tem 300 lojas e restaurantes. Consultar mesas para as 13 pessoas. Comprar antes de jantar: lojas até 21:00 e restaurantes até 23:00."),
    ("O Nakamise é calçadão plano e o carrinho anda bem nos 250 m até o Hozomon. ⚠ Mas o HONDO É ELEVADO: a frente dele é uma escadaria larga de pedra, e o próprio Hozomon tem degrau. Há rampa pelo lado, mais longa e menos óbvia — vale procurar antes de chegar com os três carrinhos na base da escada. Quem não quiser subir espera no pátio, que é plano e tem onde sentar.", "Nakamise tem 250 m de calçadão plano até o Hozomon. Para o Hondo elevado, procurar a rampa lateral ou revezar a visita com um adulto junto aos carrinhos. Hozomon também tem degraus."),
    ("★ 1 km de caminho largo sob as árvores, quase vazio de manhã. E há um detalhe que faz toda a diferença com três carrinhos: o CASCALHO É SÓ NO MEIO. Dos dois lados do caminho há faixas de laje de pedra assentadas justamente para cadeira de rodas e carrinho — andem por elas e o trajeto é liso. Quem empurrar pelo miolo vai brigar com pedra solta 1 km inteiro.", "Caminho de 1 km sob as árvores. Com carrinho, seguir as faixas de lajes de pedra nas laterais para evitar o cascalho central."),
    ("O quarteirão mais retrô de Osaka: neon de cortiço, placas de kushikatsu e a Torre Tsūtenkaku no meio. NÃO subimos na torre — são 103 m, o mais baixo dos cinco mirantes da viagem, e a vista não acrescenta nada depois do Umeda Sky e do Skytree. A graça aqui é a rua. Kushikatsu é o prato do bairro: espeto empanado, e não se molha duas vezes no molho comum.", "Shinsekai tem neon, casas de kushikatsu e a Torre Tsūtenkaku, a 103 m. O programa prevê as ruas e reserva os mirantes para Umeda Sky e Skytree. Mergulhar cada espeto uma vez no molho comunitário, antes de morder."),
    ("⚠ Vielas estreitas com banca dos dois lados e gente comendo em pé no meio: num sábado, DOIS CARRINHOS NÃO PASSAM LADO A LADO. É a mesma dificuldade do Ameyoko, e a mesma solução — combinem um ponto de encontro antes de entrar, porque lá dentro não dá para parar sem travar a rua. A Shin-Ohashi-dori, na borda, é larga e serve de rota de fuga.", "Vielas estreitas entre bancas, com movimento no sábado. Circular em fila com carrinhos e combinar reencontro antes de entrar. A Shin-Ohashi-dori oferece calçada mais larga."),
    ("A rua de cima é plana mas fica ombro a ombro à noite. Com carrinho, desçam para a TONBORI RIVER WALK, o calçadão na beira do canal: é largo, plano, tem rampa nas pontes e muito menos gente — e passa exatamente sob o letreiro do Glico. Penpenúltima noite: cheguem antes das 19:00 para escapar do pior.", "Com carrinho, seguir pela Tonbori River Walk, plana e larga junto ao canal, com rampas nas pontes e passagem sob o Glico. Chegar antes das 19:00."),
    ("Duas coisas jogam a favor de vocês. Primeiro, SEGUNDA É O MELHOR DIA POSSÍVEL — o pico é fim de semana e sexta, quando saem os lançamentos. Segundo, a senha se pega e se vai embora: peguem ASSIM QUE CHEGAREM em Shibuya, antes de qualquer outra coisa, e usem a espera na Tower Records e no cruzamento.", "O movimento aumenta no fim de semana e na sexta-feira dos lançamentos. Retirar a senha ao chegar a Shibuya e visitar a Tower Records e o cruzamento durante a espera."),
    ("⚠ O 'carrinho OK' vale só para as PASSARELAS DE VISITAÇÃO, que são elevadas, cobertas e ligadas por elevador. O salão de leilão lá embaixo é piso molhado com empilhadeira circulando, e não é lugar de carrinho nem de criança solta. As passarelas resolvem: dá para ver tudo de cima sem descer.", "Usar as passarelas elevadas, cobertas e com elevadores para observar o mercado. Manter carrinhos e crianças afastados do salão de leilão, com piso molhado e empilhadeiras."),
    ("800 m de lojas que abastecem os restaurantes de Tokyo: facas de aço japonês feitas à mão, panelas, louça, e as réplicas de comida em plástico que ficam nas vitrines — dá para comprar uma. É a rua de facas mais séria do Japão, e a maioria das lojas afia e grava o nome na lâmina na hora.", "800 m de lojas de facas, panelas, louças e réplicas de comida que abastecem restaurantes de Tokyo. Consultar afiação e gravação do nome."),
    ("⚠ Corredor estreito sob a linha do trem: DOIS CARRINHOS NÃO PASSAM LADO A LADO, e em domingo de tarde anda-se em fila. Quem estiver com carrinho vai mais devagar que o resto — combinem um ponto de encontro antes de entrar, porque dentro não dá para esperar parado sem travar a rua.", "Circular em fila no corredor estreito do Ameyoko, com um adulto por carrinho. Combinar reencontro antes de entrar."),
    ("Calçada larga, plana e com rebaixamento em toda esquina — e no sábado à tarde a própria avenida fica sem carro, com mesa e cadeira postas no meio do asfalto. Depois do Tsukiji apertado, é o alívio do dia para quem empurra carrinho. Todas as lojas grandes têm elevador e fraldário.", "Calçadas largas, planas e com rebaixamento. No sábado à tarde, a avenida fecha aos carros. Procurar elevadores e fraldários nas lojas grandes."),
    ("🛒 AQUI SE COMPRA: é a avenida das marcas e da arquitetura — e onde ficam as UNIQLO e GU grandes de Harajuku, na Meiji-dori. O Kiddy Land tem cinco andares de brinquedo, um por franquia (Snoopy, Studio Ghibli, Sanrio, Rilakkuma). É o contraponto caro da Takeshita, a 400 m dali.", "🛒 Marcas e arquitetura em Omotesando; UNIQLO e GU na Meiji-dori. Kiddy Land com cinco andares de brinquedos, incluindo Snoopy, Studio Ghibli, Sanrio e Rilakkuma. Takeshita fica a 400 m."),
    ("A plateia de um ato fica no 4º andar, com entrada própria à esquerda da fachada, e o carrinho não sobe. Quem for vai sem ele. O subsolo, esse sim, é plano e livre: o Kobikicho Hiroba tem loja, doce e café, e entra-se sem ingresso nenhum — é onde o resto do grupo espera.", "A plateia de um ato fica no 4º andar, com entrada à esquerda. Ir sem carrinho. Os demais podem aguardar no Kobikicho Hiroba, no subsolo, com lojas, doces e café de acesso livre."),
    ("O santuário xintoísta coloriu do lado do templo budista, quase sempre vazio porque todo mundo para no Sensoji. A Hoppy-dori, ao lado, tem izakayas que abrem de dia — é a solução prática para almoçar com um grupo de 13, porque as mesas ficam na calçada e dá para juntar.", "Visitar o santuário xintoísta ao lado do Sensoji. Para almoçar na Hoppy-dori, consultar mesas próximas para as 13 pessoas."),
    ("A rua é plana e no domingo à tarde vira calçadão, o que com três carrinhos muda o dia inteiro. ⚠ MAS as lojas são verticais e apertadas: Super Potato e Mandarake têm escada estreita e nenhum elevador útil. Combinem revezamento na porta — quem sobe, sobe sem carrinho.", "No domingo à tarde, circular pelo calçadão da Chuo-dori. Super Potato e Mandarake têm acessos estreitos por escadas; combinar revezamento com um adulto junto aos carrinhos."),
    ("🛒 AQUI SE COMPRA: moda jovem e papelaria kawaii, no quarteirão mais barato de Harajuku. A 200 m fica a FENDER FLAGSHIP TOKYO, única loja-conceito da marca no mundo. Rua estreita e lotadíssima — o carrinho não passa entre 11:00 e 17:00; é canguru ou revezamento.", "🛒 Moda jovem e papelaria kawaii em Harajuku. FENDER FLAGSHIP TOKYO a 200 m. Entre 11:00 e 17:00, considerar canguru ou revezamento na rua estreita e movimentada."),
    ("O terreno é amplo, plano e de cascalho — o carrinho anda bem pelos jardins. Mas o Palácio Ninomaru se percorre DESCALÇO por corredores de madeira, com o carrinho parado na entrada: são uns 800 m de circuito interno de meia. Fraldário perto do portão leste.", "Jardins amplos, planos e de cascalho. Deixar o carrinho na entrada do Ninomaru e percorrer descalço os cerca de 800 m de corredor de madeira. Fraldário perto do portão leste."),
    ("Shinsekai é plano e a rua é larga — carrinho anda bem. As casas de kushikatsu são apertadas e quase todas têm balcão em vez de mesa; para 13 pessoas, melhor dividir em dois ou três grupos ou comer em pé, como todo mundo faz ali.", "Shinsekai tem ruas planas e largas. As casas de kushikatsu têm pouco espaço e muitos lugares de balcão; dividir as 13 pessoas em dois ou três grupos."),
    ("Prédio de museu com elevador, rampa e fraldário; salas amplas e piso liso — o carrinho entra em tudo. É o oposto do Ameyoko em conforto, e o par dos dois no mesmo dia funciona bem: uma hora de silêncio depois do aperto da rua.", "O museu tem elevador, rampa, fraldário e salas amplas com piso liso para circular com carrinho. A visita oferece uma pausa no passeio de rua pelo Ameyoko."),
    ("MIRANTE ABERTO em anel, ligando as duas torres — chegar por volta das 17h30 pega o pôr do sol (~18:00) e a cidade acendendo. INCLUÍDO no Osaka Amazing Pass. No subsolo há a Takimi-koji, uma rua cenográfica da Osaka de 1920.", "Mirante aberto em anel entre as duas torres. Chegar por volta das 17h30 para o pôr do sol (~18:00). Incluído no Osaka Amazing Pass. No subsolo, Takimi-koji recria uma rua da Osaka de 1920."),
    ("As três baldeações acontecem TODAS dentro da estação, sem sair para a rua e sem corredor comprido. É o oposto do caminho pela Estação de Tokyo, onde a plataforma da Keiyo fica no 4º subsolo, a uns 600 m do corpo principal.", "As três baldeações são internas. A rota evita o acesso à Keiyo no 4º subsolo de Tokyo, a cerca de 600 m do corpo principal."),
    ("⚠ ESCADARIA DE PEDRA — o pior terreno da viagem. Ninenzaka e Sannenzaka são degraus largos e irregulares em ladeira. Existe desvio plano pela Kodai-ji-dori, mas perde-se justamente a rua bonita. Canguru resolve.", "Ninenzaka e Sannenzaka têm degraus de pedra irregulares em ladeira. Usar canguru ou seguir o desvio plano pela Kodai-ji-dori."),
    ("A base e o Senbon Torii (o trecho famoso de torii lado a lado) são PLANOS e pavimentados — carrinho vai bem. ⚠ Depois do santuário Okusha começam os degraus: dali para o topo é canguru, e são 233 m de subida.", "A base e o Senbon Torii têm piso plano e pavimentado. Após o Okusha, usar canguru nos degraus; a trilha completa tem 233 m de subida."),
    ("A \"cozinha de Osaka\": 580 m de mercado coberto. Ostra grelhada, sashimi, atum, wagyu na brasa e melão — tudo servido na hora, para comer em pé. Muita banca fecha às 17h e algumas não abrem às quartas.", "Mercado coberto de 580 m, com ostras grelhadas, sashimi, atum, wagyu na brasa e melão para comer junto às bancas. Muitas fecham às 17h; algumas não abrem às quartas."),
    ("★ O MELHOR TRECHO DA VIAGEM PARA CARRINHO: 2 km planos, pavimentados, à beira do canal, em descida suave e com sombra. Se for para escolher uma coisa em Kyoto para fazer com os 3 carrinhos, é esta.", "Recomendado para os 3 carrinhos: 2 km planos e pavimentados à beira do canal, em descida suave e com sombra."),
    ("Parque enorme, plano e asfaltado — dos melhores lugares da viagem para carrinho. ⚠ A TORRE tem elevador só até o 5º andar: os 3 últimos são escada. Quem for ao topo, sobe de canguru.", "Parque plano e asfaltado para circular com carrinho. Na torre, o elevador vai até o 5º andar e os 3 últimos têm escadas; usar canguru para subir."),
    ("Percurso de mão única em cascalho compactado, plano e largo. Carrinho de rodinha pequena sacode, mas vai. ⚠ O ÔNIBUS 205 é o problema real — ver observação sobre ônibus de Kyoto.", "Percurso de mão única em cascalho compactado, plano e largo. Rodas pequenas podem trepidar. Conferir as orientações de transporte de Kyoto para o ônibus 205."),
    ("A floresta engana todo mundo: parece mata antiga, mas as 100.000 árvores foram TODAS plantadas à mão em 1920, doadas de todo o Japão. Tem pouco mais de cem anos e é obra humana.", "As 100.000 árvores foram plantadas à mão em 1920, com doações de todo o Japão."),
    ("Dia adicional sem atrações definidas. Usar livremente o tempo após a chegada e os procedimentos de hospedagem. A programação original de Kyoto permanece em 19, 20 e 21/03.", "Usar o tempo livre após a chegada e os procedimentos de hospedagem. Os passeios de Kyoto ficam em 19, 20 e 21/03."),
    ("⚠ RESERVEM O ESPAÇO DE BAGAGEM GRANDE (últimas fileiras) — é gratuito, mas exige reserva prévia e com 3 carrinhos vocês vão precisar. Sem reserva, cobram ¥1.000 por peça.", "Reservar gratuitamente o assento com espaço para bagagem nas últimas fileiras, conforme as medidas das malas. Sem reserva, há cobrança de ¥1.000 por peça."),
    ("⚠ Omoide Yokocho são becos de 1,5 m com bares de 6 lugares — carrinho não entra. Kabukicho é plano, mas é área de vida noturna: avaliem se querem levar os bebês à noite.", "Omoide Yokocho tem becos de 1,5 m e bares de 6 lugares; manter carrinhos fora dos becos. Avaliar a visita noturna a Kabukicho com os bebês."),
    ("Pátios de cascalho fino e planos, com rampa de madeira na entrada dos salões. Descalço dentro dos pavilhões — meia é boa ideia. Espaço de sobra para os três carrinhos.", "Pátios planos de cascalho fino e rampas de madeira na entrada dos salões. Levar meias e tirar os sapatos nos pavilhões."),
    ("Terreno do templo é plano e de cascalho, e o aqueduto se vê de baixo, sem subir. Só o portão Sanmon e o Hojo têm escada — e são os trechos pagos, que dá para pular.", "Terreno plano de cascalho, com vista do aqueduto a partir do chão. Sanmon e Hojo têm escadas e ingresso separado; o grupo pode manter a visita externa."),
    ("★ Parque plano, gramado, caminho largo, banheiro com fraldário. O melhor lugar de Tokyo para deixar os bebês dormirem no carrinho enquanto o grupo faz piquenique.", "Parque plano, com gramado, caminhos largos e banheiro com fraldário para o piquenique com os bebês."),
    ("⚠ CANGURU OBRIGATÓRIO. São 20 min de trilha de terra em subida, ~160 m de desnível, sem alternativa. Carrinho NÃO sobe — há guarda-volumes na bilheteria da base.", "Usar canguru nos 20 min de trilha de terra em subida, ~160 m de desnível. Deixar o carrinho no guarda-volumes da bilheteria."),
    ("Jardim de passeio em volta de um lago, com caminho de terra batida e plano — o carrinho anda bem. Só os pavilhões exigem descalçar, e eles são opcionais.", "Jardim em volta de um lago, com caminho plano de terra batida. Tirar os sapatos para entrar nos pavilhões opcionais."),
    ("Ruas de vila, estreitas e sem calçada, com carro passando. Carrinho passa, mas exige atenção. Cafés minúsculos: quase nenhum comporta carrinho aberto.", "Ruas estreitas, sem calçada e com passagem de carros. Circular com atenção e conferir espaço nos cafés antes de entrar com o carrinho."),
    ("Omoide Yokocho: yakitori em bancas minúsculas de 6 lugares. Kabukicho: bares, karaokê e arcades — a cabeça do Godzilla fica no alto do prédio da Toho.", "Omoide Yokocho: yakitori em casas de 6 lugares. Kabukicho: bares, karaokê, arcades e cabeça do Godzilla sobre o prédio da Toho."),
    ("Galeria coberta, plana e reta do começo ao fim, larga o bastante para carrinho. Tem toldo nos 2,6 km inteiros — é o melhor plano de chuva de Osaka.", "Galeria plana, reta e coberta ao longo dos 2,6 km, com espaço para circular com carrinho."),
    ("Bambuzal é caminho plano e pavimentado. ⚠ Estreito e lotadíssimo entre 10h e 15h — vá antes das 9h ou depois das 16h e o carrinho passa tranquilo.", "Bambuzal plano e pavimentado, com passagem estreita. Ir antes das 9h ou depois das 16h para evitar o maior movimento entre 10h e 15h."),
    ("GRÁTIS e é o corredor de cerejeiras mais bonito de Kyoto — 400 árvores sobre o canal. Vai do Ginkaku-ji até o Nanzen-ji, tudo em descida suave.", "Acesso gratuito ao caminho de 400 cerejeiras junto ao canal, do Ginkaku-ji ao Nanzen-ji, em descida suave."),
    ("Uma linha só, sem baldeação — que é o que se quer com sacola nas duas mãos. A caminhada de Akihabara até Iwamotocho é plana e leva uns 7 min.", "Retorno sem baldeação. Caminhar cerca de 7 min de Akihabara até Iwamotocho por percurso plano."),
    ("A foto mais famosa do Japão (pagode + Fuji + sakura). ⚠ A sakura DALI floresce em ABRIL — em março você provavelmente pega só o pagode.", "Pagode com o Fuji ao fundo. A sakura local costuma florescer em abril; planejar a visita de março sem contar com flores."),
    ("⚠ PROIBIDO fotografar gueixas nas vielas privadas de Hanami-koji — multa de ¥10.000. O canal Shirakawa é o trecho mais bonito à noite.", "Respeitar a proibição de fotos nas vielas privadas de Hanami-koji e a multa anunciada de ¥10.000. Visitar o canal Shirakawa à noite."),
    ("⚠ ÚLTIMA ENTRADA ÀS 16:00. Subida puxada — pesado com criança pequena no colo. No topo: macacos soltos e vista panorâmica de Kyoto.", "Última entrada às 16:00. Avaliar o esforço da subida com criança no colo. No topo, observar os macacos soltos e a vista de Kyoto."),
    ("Fecha o dia no mesmo lugar de sempre. Se sobrar fôlego: cruzeiro Tombori River (¥1.200, 20 min, também incluído no Amazing Pass).", "Jantar em Dotonbori. Se houver tempo, considerar o Tombori River Cruise: ¥1.200, 20 min, incluído no Amazing Pass."),
    ("Sorte grande: seu Airbnb (Ojima) tem linha DIRETA com Shinjuku. Guarde essa informação — ela resolve metade dos dias em Tokyo.", "A Toei Shinjuku liga Shinjuku diretamente a Ojima, perto da hospedagem."),
    ("Ryokan tem tatame: carrinho fica na entrada. Quarto japonês com futon no chão é ótimo para bebê — sem risco de queda de cama.", "Deixar o carrinho na entrada do quarto de tatame. O futon fica no chão."),
    ("Metrô Tozai + Karasuma até a Estação de Kyoto — 10 min, uma baldeação — e 10 min a pé pela saída Hachijō (sul)", "Metrô Tozai e Karasuma até a Estação de Kyoto: 10 min, uma baldeação. Depois, 10 min a pé pela saída Hachijō, ao sul."),
    ("Parque plano à beira do lago, com calçada larga. Ótimo com carrinho. Vento forte e frio em março — leve manta.", "Parque plano à beira do lago, com calçada larga. Levar manta para o vento frio de março."),
    ("A Hanzomon liga Shibuya a Sumiyoshi SEM TROCA — depois é 1 parada até Ojima. Melhor rota noturna do grupo.", "Hanzomon direta de Shibuya a Sumiyoshi; depois, 1 parada até Ojima."),
    ("Pátio de terra batida, plano e amplo. Só o interior do pagode tem escada — a vista de fora já vale.", "Pátio amplo e plano, de terra batida. O interior do pagode tem escadas; é possível visitá-lo por fora."),
    ("Tudo plano. O cruzamento tem semáforo longo — dá tempo de atravessar com 3 carrinhos sem correria.", "Cruzamento plano. Aguardar o sinal e atravessar com os 3 carrinhos juntos."),
    ("Calçadão plano à beira do canal. Multidão pesada das 19h às 21h — se puder, jante antes das 19h.", "Calçadão plano junto ao canal. Considerar maior movimento das 19h às 21h e jantar antes das 19h."),
    ("Santuário pequeno, plano, quase sempre vazio. Entra e sai de carrinho sem problema.", "Santuário pequeno e plano, com acesso para carrinho."),
    ("É o oposto do museu em conforto, e é de propósito que um vem depois do outro.", "O roteiro combina a visita ao museu com as compras no Ameyoko."),
    ("⚠ ISTO PARTE O GRUPO NA PORTA SE NINGUÉM SOUBER:", "⚠ COMPRA DOS INGRESSOS:"),
    ('Austrália e Chile saíram deste itinerário. ', ''),
    ('A pendência de visto australiano deixa de se aplicar a esse itinerário. ', ''),
    ('K-style anterior cancelado conforme confirmação de 06/10/2026. ', ''),
    ('K-style anterior cancelado. ', ''),
    ('O programa restaurado coloca Umeda Sky em 16/03 e castelo/Shitennoji em 17/03.', 'Umeda Sky fica em 16/03, e castelo/Shitennoji em 17/03.'),
    ('A economia calculada anteriormente para 17–18/03 não é uma cotação válida; confirmar', 'Confirmar'),
    ('O programa anterior foi restaurado, com a visita depois de Nijō. ', 'A visita ocorre depois de Nijō. '),
    ('O antigo ônibus de retorno à Estação de Kyoto foi retirado; ', ''),
    ('O antigo ônibus noturno para a Estação de Kyoto foi retirado; ', ''),
    ('O antigo ônibus noturno para Kyoto foi retirado. ', ''),
    ('O antigo total precisa dessas tarifas para a comparação.', 'A comparação depende das tarifas dos acessos ao hotel.'),
    ('A hospedagem agora fica em Gion; ', 'A hospedagem fica em Gion; '),
    ('A partida agora ocorre em Gion, ', 'A partida ocorre em Gion, '),
    ('O acesso inicial usa ', 'O acesso usa '),
    ('O acesso a pé passa a ', 'O acesso a pé segue por '),
]


# Revisão dos textos extraídos, conforme core/regras.md.
TROCAS.extend([
  [
    "Sair 06:40 do hotel para estar no portão às 08:15, uns 45 min antes da abertura — é essa antecedência que resolve o Fantasy Springs.\nEsta NÃO é a rota óbvia, e é de propósito. O caminho pela Estação de Tokyo custa 10 a 15 min só de caminhada subterrânea até a Keiyo (20 min se vierem do lado do Shinkansen), obriga a uma baldeação pela rua em Kinshicho e joga o grupo na JR Sobu no pico das 07:30. Por Morishita–Tsukishima–Shin-Kiba são 49 min, ¥516, três baldeações todas dentro da catraca, e os quatro trechos correm no sentido contrário ao do rush.",
    "Sair do hotel às 06:40 para chegar ao portão às 08:15, cerca de 45 min antes da abertura, e seguir para o Fantasy Springs.\nUsar a rota por Morishita–Tsukishima–Shin-Kiba: 49 min, ¥516 e três baldeações internas. Os quatro trechos seguem no sentido contrário ao fluxo principal do rush. A alternativa por Kinshicho exige baldeação pela rua e usa a JR Sobu no pico das 07:30. Na Estação de Tokyo, considerar de 10 a 15 min a pé até a Keiyo, ou 20 min desde o lado do Shinkansen."
  ],
  [
    "⚠ O DisneySea NÃO é caminhável a partir de Maihama (a Disneyland é) — precisa do monotrilho: ¥300 por trecho, ou passe livre do dia por ¥700, que só compensa para quem for usar mais de duas vezes.\nPreço é dinâmico: adulto ¥7.900–10.900, júnior 12–17 ¥6.600–9.000, criança 4–11 ¥4.700–5.600, até 3 anos grátis. Quarta-feira 24/03 cai em férias escolares japonesas e começo de sakura, ou seja, no TOPO da faixa — os ¥10.500 lançados estão dentro, mas sem folga. A venda abre 2 meses antes, e o calendário oficial de horários só sai 6 a 8 semanas antes.\nAlturas mínimas: 90 cm no SeaRider e no Flounder's; 102 cm no Soaring, na Tower of Terror e no Peter Pan; 117 cm na Indiana Jones, na Raging Spirits e na Journey. Frozen Journey, Rapunzel e Tinker Bell não têm altura mínima — basta a criança sentar firme sozinha.",
    "De Maihama ao DisneySea, usar o monotrilho: ¥300 por trecho ou ¥700 no passe diário, que passa a compensar acima de duas viagens. A Disneyland tem acesso a pé desde Maihama.\nIngressos com preço dinâmico: adulto ¥7.900–10.900, júnior 12–17 ¥6.600–9.000, criança 4–11 ¥4.700–5.600; até 3 anos, gratuito. Para quarta-feira 24/03, nas férias escolares japonesas e no começo da sakura, planejar valor próximo ao teto da faixa e conferir a provisão de ¥10.500. A venda abre 2 meses antes; o calendário oficial de horários é publicado de 6 a 8 semanas antes.\nAlturas mínimas: 90 cm no SeaRider e no Flounder's; 102 cm no Soaring, na Tower of Terror e no Peter Pan; 117 cm na Indiana Jones, na Raging Spirits e na Journey. Frozen Journey, Rapunzel e Tinker Bell dispensam altura mínima e exigem que a criança fique sentada firme, sozinha."
  ],
  [
    "⚠ MUDOU A REGRA, E PARA MELHOR. Até 31 de março de 2025 as quatro atrações exigiam Standby Pass ou Premier Access. Desde 1º de abril de 2025 o Standby Pass ACABOU: as quatro têm fila comum e qualquer pessoa entra sem passe nenhum. Não há mais nada para garantir no aplicativo, e não vale perder os primeiros minutos do dia mexendo no celular.\nO que sobra é o Disney Premier Access, pago e opcional: cerca de ¥2.000 por pessoa POR ATRAÇÃO, comprado só dentro do parque pelo app, um de cada vez, com o próximo liberando 60 min depois. Existe para Frozen Journey, Rapunzel e Peter Pan — a Tinker Bell's Busy Buggies não tem versão paga.\nFazer as contas antes de decidir: os 10 que pagam (8 adultos e 2 adolescentes) em 3 atrações dá ¥60.000, quase R$ 2.200, ou seja quase 60% do que o grupo gasta em ingressos. A estratégia barata é a mesma de sempre: entrar na abertura e ir DIRETO para o Fantasy Springs, deixando o resto do parque para depois. O Premier Access fica como carta na manga, para uma atração só, se a fila de alguma passar de 90 min.",
    "Desde 1º de abril de 2025, as quatro atrações usam fila comum, sem Standby Pass. Até 31 de março de 2025, exigiam Standby Pass ou Premier Access.\nO Disney Premier Access permanece pago e opcional: cerca de ¥2.000 por pessoa e atração. Comprar pelo app dentro do parque, um por vez, com a próxima compra liberada após 60 min. Disponível para Frozen Journey, Rapunzel e Peter Pan; Tinker Bell's Busy Buggies usa fila comum.\nPara os 10 pagantes, 8 adultos e 2 adolescentes, o acesso às 3 atrações soma ¥60.000, quase R$ 2.200 e cerca de 60% do gasto do grupo com ingressos. Entrar na abertura e visitar primeiro o Fantasy Springs. Considerar Premier Access para uma atração restante se a fila passar de 90 min."
  ],
  [
    "Saindo do parque às 20:40 chega-se ao hotel por volta das 22:15 — sobram mais de duas horas de folga, então a volta não é aperto.\nO gargalo não é o trem, é o monotrilho no fechamento: às 21:05 o parque inteiro está na fila. Saiam 20:30–20:40, ou fiquem tomando um café e saiam 21:30.\n⚠ Depois das 23:20 a corrente quebra: o trem até sai de Maihama, mas a baldeação para a Toei Shinjuku já não fecha e a viagem vira espera pelo primeiro trem das 05:00. A última saída de Maihama que ainda chega em Ojima no mesmo dia é por volta das 23:10.",
    "Saída prevista do parque às 20:40, com chegada ao hotel por volta das 22:15. O horário deixa mais de duas horas até a última conexão de referência.\nPara reduzir a espera no monotrilho, sair entre 20:30–20:40 ou aguardar até 21:30. Às 21:05, considerar a concentração de visitantes após o fechamento.\nConferir as conexões no dia. A última saída de Maihama com conexão a Ojima é por volta das 23:10. Depois das 23:20, a baldeação para a Toei Shinjuku pode exigir espera pelo primeiro trem das 05:00."
  ],
  [
    "Mil cerejeiras de 65 espécies em 58 hectares, e por causa da variedade a florada aqui dura semanas em vez de dias — é o hanami mais confiável de Tokyo justamente para quem não sabe se pegou a data certa. ¥500 por adulto, ¥250 estudante e 65+, grátis até o ginásio.\n⚠ PROIBIDO ÁLCOOL, e revistam bolsa no portão — não é o hanami de piquenique com cerveja que se vê nas fotos; esse é o Ueno. Aqui é jardim, e é silencioso.\nCostuma fechar às segundas, mas NA TEMPORADA DA SAKURA (25/03 a 24/04) abre todos os dias — e 25/03 é justamente o primeiro dia dessa janela. Em alguns fins de semana e feriados da temporada passou a exigir reserva online, anunciada poucas semanas antes; numa quinta-feira normalmente não, mas confiram umas três semanas antes, porque é o único item do dia que pode virar bloqueio total.\n💴 O dia é todo Toei, mas de pouca quilometragem: ¥280 de Ojima a Shinjuku-sanchome e ¥280 na volta, mais ¥180 de Oedo se não quiserem fazer a pé os 1,3 km até o observatório. Dá ¥560 a ¥740 por adulto no avulso, contra ¥700 do Toei Marugoto Kippu — o passe não compensa mais. Carreguem Suica e paguem por viagem.",
    "Mil cerejeiras de 65 espécies em 58 hectares, com floração em períodos diferentes ao longo de semanas. Entrada: ¥500 adulto, ¥250 estudante e pessoas com 65 anos ou mais; gratuito até o ginásio.\nO parque proíbe álcool e inspeciona bolsas no portão.\nCostuma fechar às segundas, com abertura diária na temporada de sakura, de 25/03 a 24/04. Em alguns fins de semana e feriados, exige reserva online, anunciada poucas semanas antes. Para a visita de quinta-feira, conferir o site oficial cerca de três semanas antes e reservar se a data constar na lista.\nOs trechos de Toei entre Ojima e Shinjuku-sanchome custam ¥280 na ida e ¥280 na volta. A Oedo opcional custa ¥180 para evitar os 1,3 km a pé até o observatório. Total avulso: ¥560 a ¥740 adulto, conforme o percurso, comparado a ¥700 do Toei Marugoto Kippu. Usar Suica por viagem no programa a pé; comparar com o passe se incluir a Oedo."
  ],
  [
    "São 202 m, de graça, no alto da prefeitura de Tokyo.\n⚠ SUBAM PELA TORRE SUL. São duas torres com elevadores separados e horários diferentes: a NORTE fecha às 17:30, ou seja, quem entrar nela não pega pôr do sol nenhum. Só a SUL vai até as 22:00. O pôr do sol de 25/03 é às 17:56 — subir por volta das 17:05 pega a cidade acesa e o céu ainda claro, contando 20 a 30 min de fila de elevador nesse horário, que é o mais concorrido do dia.\nHoje não há hora marcada em lugar nenhum, então isto é escolha e não corrida: quem quiser o pôr do sol sobe às 17:05, quem preferir esticar no Gyoen sobe depois do jantar. É de graça nos dois casos.",
    "Observatório gratuito a 202 m, no alto da prefeitura de Tokyo.\nUsar a Torre Sul, aberta até as 22:00. A Torre Norte tem elevador separado e fecha às 17:30. O pôr do sol de 25/03 é às 17:56; subir por volta das 17:05, considerando de 20 a 30 min de fila para o elevador.\nO dia tem horários flexíveis: visitar às 17:05 para acompanhar o pôr do sol ou permanecer mais tempo no Gyoen e subir depois do jantar."
  ],
  [
    "O templo mais antigo de Tokyo, de 645, com a lanterna vermelha de 4 m no Kaminarimon e 250 m de barracas no Nakamise até o pátio. Chegar às 08:30 pega tudo ainda vazio: o Nakamise só abre às 09:30, mas o terreno do templo é aberto e de graça o tempo todo, e às 10:00 vira fila indiana.\n⚠ ATENÇÃO NA BALDEAÇÃO: a linha Toei Asakusa NÃO passa em Bakuro-yokoyama. Desce-se na Bakuro-yokoyama (Toei Shinjuku) e caminha-se uns 250 m por passagem subterrânea até a HIGASHI-NIHOMBASHI, que é a estação da Toei Asakusa — nome diferente na placa, mesma baldeação, mesma passagem de ¥220. É onde um grupo de 13 se perde se ninguém avisar.",
    "Sensoji, o templo mais antigo de Tokyo, fundado em 645. Ver a lanterna vermelha de 4 m no Kaminarimon e os 250 m de barracas do Nakamise até o pátio. Chegar às 08:30, antes da abertura do Nakamise às 09:30 e do aumento de movimento por volta das 10:00. O terreno do templo tem acesso gratuito e aberto.\nDe Bakuro-yokoyama, na Toei Shinjuku, caminhar cerca de 250 m pela passagem subterrânea até Higashi-nihombashi, onde embarca a Toei Asakusa. A tarifa de ¥220 inclui a baldeação. Combinar o percurso com as 13 pessoas e seguir as placas da linha."
  ],
  [
    "As duas margens do rio Sumida, com cerejeiras dos dois lados e o Skytree ao fundo — é a foto de hanami mais fácil de Tokyo, e não cobra nada. Historicamente Tokyo começa a florir por volta de 24/03, então em 26/03 há chance real de pegar a abertura, mas não o pico. Se as árvores ainda estiverem em botão, a caminhada de beira de rio continua valendo pela vista da torre.\nDaqui sai a SUMIDA RIVER WALK, passarela só de pedestres de 160 m aberta em 2020, sem um degrau, que leva ao pé do Skytree em 10 min passando pelo Tokyo Mizumachi — sem cruzar avenida e sem precisar de trem.",
    "Caminhar gratuitamente pelas margens do Sumida, com cerejeiras e vista do Skytree. A abertura histórica da florada em Tokyo ocorre por volta de 24/03; em 26/03, as árvores podem estar começando a florir ou ainda em botão. Acompanhar a previsão para a visita.\nA Sumida River Walk, passarela de pedestres de 160 m aberta em 2020, liga o parque ao Skytree por um percurso sem degraus e sem cruzar avenida. Considerar 10 min a pé, passando pelo Tokyo Mizumachi."
  ],
  [
    "Subir por volta das 17:00 pega dia, pôr do sol (17:57) e noite na mesma visita — é o melhor uso do ingresso.\n⚠ O PREÇO MUDA CONFORME ONDE SE COMPRA: ¥2.100 no antecipado com data marcada em dia de semana, contra ¥2.400 na bilheteria. Para o grupo (8 adultos e 2 adolescentes, bebês não pagam) a diferença é de cerca de ¥19.900 contra ¥22.800 — quase ¥3.000 por comprar antes. Tembo Deck a 350 m; com a Galleria dos 450 m sai ~¥3.100–3.500.\nNão precisa de trem: a Sumida River Walk liga o parque ao pé da torre a pé, plana, aberta das 07:00 às 22:00.",
    "Subir por volta das 17:00 para acompanhar o pôr do sol às 17:57 e a iluminação da cidade.\nIngresso adulto em dia de semana: ¥2.100 antecipado, com data marcada, ou ¥2.400 na bilheteria. Para 8 adultos e 2 adolescentes, com bebês gratuitos, a estimativa é ¥19.900 antecipado e ¥22.800 na bilheteria, diferença próxima de ¥3.000. Tembo Deck a 350 m; ingresso com Galleria a 450 m por ~¥3.100–3.500.\nChegar a pé pela Sumida River Walk, plana e aberta das 07:00 às 22:00."
  ],
  [
    "O teamLab de pisar dentro: chão de água com carpas de luz que se desmancham ao encostar, sala de espelhos e o jardim de orquídeas suspensas. Ficou prorrogado até o fim de 2027, então março está garantido.\n⚠ ELE ABRE O DIA, E ISSO É UMA COMPRA, NÃO UMA DECISÃO DE MANHÃ. O ingresso tem HORA MARCADA, e a faixa das 09:00 de sábado é a primeira a esgotar — se ela não for comprada com antecedência, o dia inteiro se desmonta, porque é ela que libera o Tsukiji antes das 14:00 e a tarde inteira em Ginza.\n💴 Preço dinâmico a partir de ¥3.600 o adulto, e sábado sai mais caro que dia de semana. De 12 a 18 anos ¥2.800, de 4 a 12 ¥1.500, até 3 anos grátis.\nBoa notícia sobre a água: A TOALHA É DELES. Depois de cada sala molhada há funcionário entregando toalha limpa para secar o pé, e quem molhar a roupa consegue toalha emprestada. ⚠ Mas roupa molhada NÃO PASSA para a obra seguinte — mandam trocar, por segurança. Com criança, vale levar uma muda na mochila.",
    "O teamLab Planets tem salas com água e projeções, espelhos e um jardim de orquídeas suspensas. O funcionamento foi prorrogado até o fim de 2027.\nComprem o ingresso com hora marcada para as 09:00 de sábado com antecedência. Esse horário permite seguir para o Tsukiji antes das 14:00 e visitar Ginza à tarde.\nPreço dinâmico a partir de ¥3.600 por adulto, com tarifa maior aos sábados. De 12 a 18 anos, ¥2.800; de 4 a 12, ¥1.500; até 3 anos, grátis.\nOs funcionários entregam toalhas para secar os pés depois das salas com água e emprestam toalhas para quem molhar a roupa. É preciso trocar a roupa molhada antes de seguir para a próxima obra. Levem uma muda para as crianças."
  ],
  [
    "⚠ ESTA PARADA É OPCIONAL, E DE PROPÓSITO. O Toyosu é um entreposto atacadista visto de cima: anda-se por passarelas de vidro elevadas, sem chegar perto de nada. O que faria dele um programa de verdade — o leilão de atum, entre 05:30 e 06:30 — é INALCANÇÁVEL de transporte público: o primeiro trem de Ojima sai às 05:00 e a viagem leva 50 min. Só de táxi.\nEntão a regra é simples: se o teamLab render e vocês saírem às 10:45 com disposição, são 15 min a pé pela beira do canal e mais 45 dentro. Se não, pulem sem dó e ganhem 45 minutos no Tsukiji ou em Ginza.\nQuem for: as passarelas e as lojas funcionam das 05:00 às 17:00, o telhado verde até as 23:00, e os restaurantes fecham às 15:00. Fecha domingos, feriados e algumas quartas — o calendário de 2027 só sai perto da data.\n💴 O passe da Yurikamome não compensa neste dia: são dois trechos de ¥190, ¥380 contra ¥820 do passe. Paguem avulso no IC.",
    "Visita opcional ao entreposto atacadista de Toyosu, por passarelas elevadas sobre o mercado. O leilão de atum ocorre entre 05:30 e 06:30. O primeiro trem de Ojima sai às 05:00 e a viagem leva 50 min; para chegar ao início do leilão, considerem táxi.\nSe saírem do teamLab às 10:45 e quiserem visitar Toyosu, reservem 15 min de caminhada pela beira do canal e 45 min dentro do mercado. Esse tempo também pode ser usado no Tsukiji ou em Ginza.\nAs passarelas e lojas funcionam das 05:00 às 17:00, o telhado verde até as 23:00 e os restaurantes até as 15:00. O mercado fecha aos domingos, feriados e em algumas quartas; confiram o calendário de 2027 perto da viagem.\nPaguem os dois trechos de Yurikamome no IC: ¥190 cada, total de ¥380. O passe custa ¥820."
  ],
  [
    "É a rua que ficou quando o mercado atacadista mudou para Toyosu: umas 400 bancas de tamagoyaki no espeto, ouriço na casca, ostra aberta na hora, espeto de wagyu, faca japonesa e louça. Come-se andando, não sentado.\n⚠ SÁBADO É O DIA CERTO, e não por acaso: o Tsukiji fecha aos DOMINGOS, feriados e em quartas marcadas. Não haveria como encaixá-lo no domingo 28.\n⚠ MAS ELE ESVAZIA CEDO. O horário do público é 09:00–14:00; depois disso quem abre, abre por conta. Chegando 12:35 vocês pegam a última hora e meia, com parte das bancas já recolhendo — dá para comer bem e ver a rua, mas não é o Tsukiji fervendo. Quem quiser o auge tem de inverter a manhã (veja a alternativa no mapa): o teamLab fica aberto até as 22:00, o Tsukiji não.\nNa ponta da rua fica o Namiyoke Inari, o santuário dos peixeiros, com memoriais de pedra dedicados ao sushi e ao ovo. É pequeno, é grátis e quase ninguém entra.",
    "O mercado externo do Tsukiji reúne cerca de 400 bancas, com tamagoyaki no espeto, ouriço na casca, ostras, wagyu, facas japonesas e louças. Experimentem a comida das bancas durante o passeio.\nA visita está prevista para sábado, pois o mercado fecha aos domingos, feriados e em quartas marcadas.\nO horário de referência é 09:00–14:00. Chegando às 12:35, vocês terão cerca de uma hora e meia; algumas bancas já estarão recolhendo. Para encontrar mais bancas abertas, considerem inverter a manhã conforme a alternativa do mapa. O teamLab funciona até as 22:00.\nNa ponta da rua fica o Namiyoke Inari, santuário dos peixeiros com memoriais dedicados ao sushi e ao ovo. A entrada é gratuita."
  ],
  [
    "Kabuki não precisa de quatro horas nem de fortuna: existe o ingresso de UM ATO SÓ, por ¥1.000 a ¥2.500 mais ¥110 de taxa. Um ato dura de 30 a 90 min, e há legenda em inglês para alugar.\n⚠ COMO SE COMPRA: uns 70 lugares marcados saem no antecipado, que abre ao MEIO-DIA DA VÉSPERA pela internet, e uns 20 livres são vendidos no próprio dia. São no máximo 4 por pessoa — para o grupo, precisa de mais de um comprador.\nIsto aqui é opcional de verdade: dá para dois ou três irem enquanto o resto segue para Ginza, que fica a 300 m. E mesmo quem não entrar deve parar na esquina: o prédio de 2013 refez a fachada de telhado curvo de 1889 na frente de uma torre de 29 andares, e a foto não custa nada.",
    "É possível assistir a um ato de kabuki por ¥1.000 a ¥2.500, mais ¥110 de taxa. Um ato dura de 30 a 90 min, e há legenda em inglês para alugar.\nCerca de 70 lugares marcados são vendidos online a partir do meio-dia da véspera; aproximadamente 20 lugares livres são vendidos no dia. O limite é de 4 ingressos por pessoa, então o grupo precisará de mais de um comprador.\nA visita é opcional: parte do grupo pode assistir ao ato enquanto os demais seguem para Ginza, a 300 m. O prédio de 2013 reproduz a fachada de telhado curvo de 1889 diante de uma torre de 29 andares. A fachada pode ser fotografada da rua."
  ],
  [
    "⚠ O CALÇADÃO É DAS 12:00 ÀS 17:00 de outubro a março, aos sábados, domingos e feriados, em 1.100 m da Chuo-dori. Chegando 15:25 sobra 1h35 de avenida sem carro — e é CANCELADO se chover.\n🛒 AQUI SE COMPRA: o ITOYA são doze andares só de papelaria, do lápis de ¥100 à caneta de vitrine, e costuma virar a loja preferida de quem nem liga para papelaria. A UNIQLO de Ginza é a maior do mundo, também com doze andares, e a MUJI carro-chefe tem padaria, mercado e um andar inteiro de organização de casa. O GINZA SIX guarda um segredo: o terraço do último andar é aberto, gratuito e quase sempre vazio.\nPara o jantar, os andares de restaurante do Ginza Six e do Tokyu Plaza sentam 13 pessoas sem reserva fora do pico. Yurakucho, a 600 m, tem as izakayas debaixo dos trilhos — mais baratas e mais divertidas, mas de mesa pequena para o grupo.\nA volta é toda Toei: Higashi-ginza até Higashi-nihombashi, passagem interna até Bakuro-yokoyama e a Shinjuku direto até Ojima, ¥220 numa passagem só.",
    "O calçadão da Chuo-dori funciona das 12:00 às 17:00 de outubro a março, aos sábados, domingos e feriados, em um trecho de 1.100 m. A chegada prevista para 15:25 deixa 1h35 para caminhar pela avenida fechada aos carros. Em caso de chuva, o calçadão é cancelado.\nA Itoya tem doze andares de papelaria, com itens a partir do lápis de ¥100. A Uniqlo de Ginza também tem doze andares. A loja principal da Muji inclui padaria, mercado e um andar de organização da casa. O terraço do último andar do Ginza Six é aberto e gratuito.\nPara jantar, consultem mesas para as 13 pessoas nos andares de restaurantes do Ginza Six e do Tokyu Plaza, preferindo horários fora do pico. Yurakucho fica a 600 m e reúne izakayas sob os trilhos, com mesas menores para o grupo.\nNa volta, usem a Toei de Higashi-ginza a Higashi-nihombashi, a passagem interna para Bakuro-yokoyama e a Shinjuku até Ojima. A passagem custa ¥220."
  ],
  [
    "Saiam com folga: a Estação de Tokyo é gigante e a plataforma do Shinkansen fica longe de qualquer entrada.\n⚠ A LINHA TOEI ASAKUSA NÃO PASSA NA ESTAÇÃO DE TOKYO — quem tentar por ali para em Nihombashi ou Takaracho e ainda tem 500 a 600 m de caminhada subterrânea, com mala, até o Shinkansen. O caminho certo é outro: Toei Shinjuku DIRETO até Ogawamachi, uns 250 m de passagem interna até a AWAJICHO — mesma estação, nome diferente na placa, como Bakuro-yokoyama e Higashi-nihombashi — e a Metro Marunouchi, que entra DENTRO da Estação de Tokyo e para do lado de Marunouchi, perto das catracas do Shinkansen. São ¥286 no IC e uns 33 min, com uma baldeação só.",
    "Reservem tempo para caminhar pela Estação de Tokyo com as malas até a plataforma do Shinkansen.\nSigam pela Toei Shinjuku até Ogawamachi e caminhem cerca de 250 m pela passagem interna até Awajicho. Usem a Metro Marunouchi para chegar ao lado de Marunouchi da Estação de Tokyo, perto das catracas do Shinkansen. O percurso custa ¥286 no IC e leva cerca de 33 min, com uma baldeação.\nA Toei Asakusa atende Nihombashi e Takaracho; por essas estações ainda há 500 a 600 m de caminhada até o Shinkansen."
  ],
  [
    "⚠ RESERVAR, e reservar cedo. Sentando do lado E (janela direita no sentido de Osaka) vê-se o Monte Fuji uns 40 min depois da partida — dura menos de um minuto. O ekiben, a marmita de estação de ¥1.000–1.500, é parte da viagem.\n💴 ATENÇÃO AO PREÇO: os ¥14.720 que se lê em toda parte são de temporada normal. O período de 21 de março a 5 de abril é ALTA TEMPORADA no Tokaido, e o assento reservado sobe ¥200 — 30/03 cai dentro. São ¥14.920 por adulto: ¥8.910 de passagem mais ¥6.010 de reservado em alta. Crianças de 6 a 11 pagam metade; até 5 anos não pagam se forem no colo.\nEMBARQUEM EM TOKYO, NÃO EM SHINAGAWA, mesmo que Shinagawa pareça mais perto. O trem PARTE de Tokyo: já está parado na plataforma, vazio, e dá para subir 13 pessoas com calma. Em Shinagawa a parada dura cerca de um minuto, com corredor já ocupado — com três carrinhos, esse minuto é o que decide.",
    "Reservem os assentos com antecedência. O lado E fica na janela direita no sentido de Osaka e permite ver o Monte Fuji cerca de 40 min depois da partida, quando houver visibilidade. A vista dura menos de um minuto. O ekiben, marmita vendida na estação, custa ¥1.000–1.500.\nO valor de ¥14.720 corresponde à temporada normal. De 21 de março a 5 de abril, a alta temporada do Tokaido acrescenta ¥200 ao assento reservado. Para 30/03, a referência é ¥14.920 por adulto, formada por ¥8.910 de passagem e ¥6.010 de reserva. Crianças de 6 a 11 anos pagam metade; até 5 anos, a viagem no colo é gratuita.\nPrefiram embarcar em Tokyo, onde o trem inicia o percurso, para organizar as 13 pessoas e os três carrinhos antes da partida. Em Shinagawa, a parada dura cerca de um minuto e outros passageiros já estarão a bordo."
  ],
  [
    "Compras mantidas após o check-in. A base agora é Bentencho; o acesso a Shinsaibashi exige transporte urbano. Tarifa e tempo a conferir. Ao fim da noite, voltar ao GRAND PIA 2 por metrô, com troca em Hommachi.",
    "Após o check-in, seguir de Bentencho a Shinsaibashi por transporte urbano. Conferir a tarifa e o tempo do trajeto. Na volta, usar o metrô até o GRAND PIA 2, com troca em Hommachi."
  ],
  [
    "Noite em Dotonbori preservada. Retorno ao GRAND PIA 2 em Bentencho por Midosuji e Chuo via Hommachi. Conferir horário do último trem; esse retorno ainda não foi cotado.",
    "Após o passeio noturno em Dotonbori, voltar ao GRAND PIA 2 em Bentencho pelas linhas Midosuji e Chuo, via Hommachi. Conferir o horário do último trem e a tarifa do retorno."
  ],
  [
    "São cerca de 1.200 cerejeiras, e é o hanami mais concorrido do Japão — num domingo de florada, mais ainda. A festa vai de meados de março ao começo de abril, então 28/03 cai dentro dela com folga.",
    "O Ueno Park tem cerca de 1.200 cerejeiras e recebe muitos visitantes durante a florada, especialmente aos domingos. A festa ocorre de meados de março ao começo de abril; 28/03 está dentro desse período."
  ],
  [
    "Uma coisa boa que quase ninguém sabe: NA ALAMEDA CENTRAL (Sakura-dori) É PROIBIDO ESTENDER LONA. Os piqueniques ficam no Green Park e no Suribachiyama, então o caminho principal continua sendo caminho — o que atrapalha é gente em pé, não pano no chão. Não há churrasqueira nem barraca própria, e tudo encerra às 20:00.",
    "Na alameda central Sakura-dori, é proibido estender lona. Os piqueniques ficam no Green Park e no Suribachiyama. A alameda pode ficar cheia de pessoas em pé. Churrasqueiras e barracas próprias não são permitidas, e as atividades encerram às 20:00."
  ],
  [
    "Banheiro: o parque tem 14, poucos para o movimento do dia. Com bebê, vale usar o do Museu Nacional e o da própria estação, que têm trocador e não têm fila de hanami.",
    "O parque tem 14 banheiros, que podem ter filas nos dias de maior movimento. Com bebê, considerem os banheiros do Museu Nacional e da estação, que têm trocador."
  ],
  [
    "O museu mais antigo (1872) e maior do Japão, com a coleção nacional de arte japonesa: armadura e espada de samurai, ukiyo-e, cerâmica, budas de madeira. O prédio Honkan sozinho já é a linha do tempo do país inteiro — dá para ver só ele em 1h30. Adulto ¥1.000, universitário ¥500, e é GRÁTIS até o ensino médio e a partir dos 70.",
    "O Museu Nacional de Tokyo é o mais antigo (1872) e maior do Japão, com acervo de arte japonesa: armaduras e espadas de samurai, ukiyo-e, cerâmicas e budas de madeira. Priorizem o prédio Honkan para uma visita de 1h30. Adulto ¥1.000, universitário ¥500, gratuito até o ensino médio e a partir dos 70 anos."
  ],
  [
    "⚠ FECHA ÀS SEGUNDAS, por isso ele só cabe neste domingo. E os ¥1.000 cobrem apenas o acervo permanente: EXPOSIÇÃO ESPECIAL NO HEISEIKAN É BILHETE À PARTE, e costuma custar mais que a própria entrada. O museu tem noite estendida até as 20:00, mas só às sextas e sábados — no domingo fecha às 17:00 mesmo.",
    "O museu fecha às segundas; mantenham a visita neste domingo. Os ¥1.000 cobrem o acervo permanente. As exposições especiais no Heiseikan exigem bilhete à parte e costumam custar mais que a entrada do acervo. Às sextas e aos sábados, o museu abre até as 20:00. No domingo, fecha às 17:00."
  ],
  [
    "🛒 AQUI SE COMPRA: 400 m de banca de pechincha sob os trilhos — tênis, mala, cosmético, doce a granel e frutos do mar. O Shimura Shoten faz leilão de chocolate no grito, e a London Sports vende tênis e outdoor com desconto agressivo. O roteiro combina a visita ao museu com as compras no Ameyoko.",
    "🛒 São 400 m de barracas sob os trilhos, com tênis, malas, cosméticos, doces a granel e frutos do mar. O Shimura Shoten faz leilão de chocolate no grito, e a London Sports vende tênis e artigos de outdoor com desconto. Visitem o Ameyoko depois do museu, conforme o roteiro."
  ],
  [
    "⚠ O CALÇADÃO DE DOMINGO É DAS 13:00 ÀS 17:00, não até as 18:00: o horário muda com a estação, e de outubro a MARÇO fecha às 17:00 (de abril a setembro vai até as 18:00). São 570 m da Chuo-dori, do cruzamento de Manseibashi ao de Sotokanda 5-chome. É CANCELADO em chuva, vento forte ou previsão ruim — se chover, a rua continua tendo carro.",
    "O calçadão de domingo funciona das 13:00 às 17:00 de outubro a março e até as 18:00 de abril a setembro. São 570 m da Chuo-dori, entre os cruzamentos de Manseibashi e Sotokanda 5-chome. Em caso de chuva, vento forte ou previsão ruim, o calçadão é cancelado e a rua mantém o tráfego de carros."
  ],
  [
    "As lojas não abrem todas no mesmo horário: Yodobashi-Akiba 09:30–22:00, Super Potato só às 11:00, Mandarake mais tarde ainda. Chegando às 14:20 está tudo aberto, mas não conte com 10:00 como regra da rua.",
    "Confiram o horário de cada loja: Yodobashi-Akiba 09:30–22:00, Super Potato a partir das 11:00 e Mandarake mais tarde. A chegada prevista é às 14:20."
  ],
  [
    "Akihabara é onde o eletrônico do grupo se resolve: Yodobashi-Akiba tem nove andares e um balcão só para estrangeiro; Bic Camera, Sofmap e o Don Quijote ficam a 200 m.",
    "Comparem eletrônicos na Yodobashi-Akiba, com nove andares e balcão para estrangeiros, e na Bic Camera, Sofmap e Don Quijote, a 200 m."
  ],
  [
    "⚠ DESPACHAR NUM DOMINGO EXIGE ESCOLHER O LUGAR CERTO. O balcão comum dos Correios não abre domingo. O que abre é o guichê Yu-Yu das agências grandes — a de UENO funciona domingo das 07:00 às 18:00. Para takkyubin dentro do Japão, o mais prático é a Yamato da frente da estação de Akihabara, domingo 09:00–19:00 (a filial de Sotokanda 2-chome fecha no fim de semana). 7-Eleven e FamilyMart aceitam Yamato a qualquer hora; Lawson NÃO.",
    "Para despachar no domingo, procurem um guichê Yu-Yu das agências grandes dos Correios; o balcão comum fecha nesse dia. O guichê de Ueno funciona das 07:00 às 18:00. Para takkyubin dentro do Japão, a Yamato em frente à estação de Akihabara abre domingo das 09:00 às 19:00. A filial de Sotokanda 2-chome fecha no fim de semana. 7-Eleven e FamilyMart recebem envios Yamato a qualquer hora; Lawson não aceita."
  ],
  [
    "⚠ TAX-FREE, COMO FUNCIONA DE VERDADE: desde novembro de 2026 paga-se o preço cheio na loja. No aeroporto vocês não recebem dinheiro — o que se faz lá é a CONFIRMAÇÃO NA ALFÂNDEGA, no quiosque, com passaporte E COM A MERCADORIA EM MÃOS. Quem devolve o valor é a própria loja, depois, pelo meio que ela definir. Piso de ¥5.000 por loja por dia, prazo de 90 dias; o teto de ¥500.000 e a separação entre consumível e bem geral acabaram com o sistema novo.",
    "Desde novembro de 2026, paguem o preço cheio na loja e apresentem passaporte e mercadorias na confirmação da alfândega, no quiosque do aeroporto. A própria loja devolve o imposto depois, pelo meio que definir. O piso é de ¥5.000 por loja por dia, com prazo de 90 dias. O teto de ¥500.000 e a separação entre consumíveis e bens gerais foram encerrados no sistema novo."
  ],
  [
    "Daí vem a regra prática: mandar a caixa por takkyubin PARA O HOTEL DE OSAKA é seguro, porque a mercadoria continua com vocês e chega antes do voo. O que NÃO se pode é despachar para fora do Japão — o envio separado foi extinto em março de 2025, e mercadoria isenta remetida ao exterior faz a compra inteira perder a isenção.",
    "Para enviar a caixa por takkyubin ao hotel de Osaka, confirmem o recebimento e o prazo de entrega antes do voo. As mercadorias precisam estar com vocês na saída do país. O envio separado para fora do Japão foi extinto em março de 2025; remeter ao exterior mercadoria comprada com isenção faz a compra perder a isenção."
  ],
  [
    "⚠ SEGUNDA FECHA QUASE TODO MUSEU EM TOKYO — por isso o último dia inteiro é todo de rua, e de propósito.",
    "Muitos museus de Tokyo fecham às segundas. Neste último dia inteiro na cidade, o roteiro prioriza passeios ao ar livre."
  ],
  [
    "O santuário é GRÁTIS e não tem horário fixo o ano todo: abre e fecha conforme o sol, e o quadro do mês de março é 05:40 às 17:20. ⚠ Repare que ele FECHA ANTES DO PÔR DO SOL, que em 29/03 é às 18:00 — não dá para voltar aqui no fim da tarde.",
    "A entrada no santuário é gratuita. Os horários variam conforme o nascer e o pôr do sol; em março, funciona das 05:40 às 17:20. Em 29/03, o pôr do sol é às 18:00. Planejem a visita antes do fechamento às 17:20."
  ],
  [
    "💴 O jardim interno (Gyoen) custa ¥500 à parte e, em fim de março, não vale: as 1.500 íris que o tornam imperdível só florescem em junho. Sobram bosque silencioso e o poço Kiyomasa, com fila. Para 10 pagantes são ¥5.000 — melhor gastar o tempo no Yoyogi Park, que fica colado, é de graça e tem gramado para as crianças.",
    "O jardim interno Gyoen custa ¥500 por pessoa, ou ¥5.000 para os 10 pagantes. As 1.500 íris florescem em junho. Em março, a visita inclui o bosque e o poço Kiyomasa, que pode ter fila. O roteiro prioriza o Yoyogi Park, ao lado, gratuito e com gramado para as crianças."
  ],
  [
    "No 6º andar do Parco ficam lado a lado o Nintendo TOKYO (a única do Japão), o Pokémon Center Shibuya, a Jump Shop e a Capcom Store. A 300 m, a Tower Records ocupa nove andares de CD e vinil, com café no 8º — é a maior loja de disco do mundo. Os dois resolvem numa quadra só o que estaria espalhado por três bairros.",
    "No 6º andar do Parco ficam o Nintendo TOKYO, o Pokémon Center Shibuya, a Jump Shop e a Capcom Store. A 300 m, a Tower Records ocupa nove andares de CD e vinil, com café no 8º. Visitem os dois lugares no mesmo trecho do passeio."
  ],
  [
    "⚠ MAS O 6º ANDAR TRABALHA COM SENHA, e o papel diz a hora de ENTRAR NA FILA, não de entrar na loja. As quatro lojas dividem o mesmo andar e o transbordo de uma enche a outra: o Pokémon Center Shibuya virou o mais congestionado do país, com espera de até duas horas e fila de caixa saindo pela escada.",
    "Retirem a senha do 6º andar e confiram o horário indicado para entrar na fila. A entrada na loja depende do andamento dessa fila. As quatro lojas dividem o andar; o Pokémon Center Shibuya pode ter espera de até duas horas, com fila do caixa pela escada."
  ],
  [
    "O cruzamento mais fotografado do mundo, e de graça. Melhor vista sem pagar: o 1º andar do Starbucks do Tsutaya, de janela para a rua — cheguem antes das 17:00 para conseguir lugar. A passarela do Mag's Park, no alto do Magnet by Shibuya109, cobra pouco e olha o cruzamento na vertical.",
    "O acesso ao Shibuya Crossing é gratuito. Para ver o cruzamento de cima, considerem o 1º andar do Starbucks do Tsutaya, com janelas para a rua; cheguem antes das 17:00 para procurar lugar. A passarela do Mag's Park, no alto do Magnet by Shibuya109, tem acesso pago e vista vertical do cruzamento."
  ],
  [
    "A estátua do Hachiko é o ponto de encontro de Tóquio, e com 13 pessoas convém usá-la como tal de verdade: combinem ali antes de se espalharem pelas lojas.",
    "Combinem o encontro das 13 pessoas na estátua do Hachiko antes de se separarem para visitar as lojas."
  ],
  [
    "⚠ COMPRA DOS INGRESSOS: o ingresso ADULTO se compra online, mas o DE CRIANÇA É VENDIDO SÓ NA BILHETERIA DO 14º ANDAR, no próprio dia. Menores de 5 anos não pagam, então os três bebês entram de graça; o problema são os dois adolescentes, se tiverem menos de 18. Comprem os adultos online e cheguem com folga para resolver os dois no balcão antes de subir.",
    "Comprem os ingressos de adulto online. Os ingressos infantis são vendidos somente na bilheteria do 14º andar, no dia da visita. Menores de 5 anos não pagam, incluindo os três bebês. Se os dois adolescentes tiverem menos de 18 anos, cheguem com antecedência para comprar os ingressos deles no balcão antes de subir."
  ],
  [
    "💴 Online ¥2.700 para entrar antes das 15:00 e ¥3.400 das 15:00 em diante; na bilheteria, ¥3.000 e ¥3.700. A faixa do pôr do sol é a primeira a esgotar.",
    "💴 Online: ¥2.700 para entrar antes das 15:00 e ¥3.400 das 15:00 em diante. Na bilheteria: ¥3.000 e ¥3.700, respectivamente. Reservem com antecedência o horário do pôr do sol, que costuma esgotar primeiro."
  ],
  [
    "O PÔR DO SOL DE 29/03 É ÀS 18:00 (dado do Observatório Astronômico Nacional). Entrando por volta das 17:10 pega-se dia, poente e cidade acesa na mesma visita — que é o melhor uso possível do ingresso mais caro do dia.",
    "Em 29/03, o pôr do sol é às 18:00, segundo o Observatório Astronômico Nacional. Entrem por volta das 17:10 para acompanhar a vista durante o dia, o poente e a iluminação noturna da cidade."
  ],
  [
    "Funciona das 10:00 às 22:30, última entrada 21:20. O SKY EDGE, o canto voltado para o cruzamento, é onde sai a foto e onde a fila se forma: subam direto para lá e deixem o resto do terraço para depois.",
    "Funciona das 10:00 às 22:30, com última entrada às 21:20. O SKY EDGE fica no canto voltado para o cruzamento e costuma ter fila para fotos. Visitem esse ponto antes de percorrer o restante do terraço."
  ],
  [
    "NÃO é programa do grupo. As casas abrem às 23:00 e o último trem para Ojima sai ~00:20: ou são 80 minutos, ou a noite inteira até os trens voltarem às 05:00. Fica como opção para quem estiver sem criança e quiser ficar — a volta é de táxi, 12 km. O resto do grupo janta em Shibuya e volta de trem.",
    "Programa opcional para quem estiver sem criança. As casas abrem às 23:00 e o último trem para Ojima sai por volta de 00:20, um intervalo de 80 minutos. Quem ficar depois desse horário pode voltar de táxi, em um percurso de 12 km, ou esperar os trens voltarem às 05:00. O restante do grupo janta em Shibuya e retorna de trem."
  ],
  [
    "Shinjuku Gyoen (o melhor hanami de Tokyo)",
    "Shinjuku Gyoen (hanami)"
  ],
  [
    "FANTASY SPRINGS — a área nova",
    "FANTASY SPRINGS"
  ],
  [
    "Observatório do Governo (GRÁTIS — opcional)",
    "Observatório do Governo (gratuito, opcional)"
  ],
  [
    "EXTRA — noite em Shibuya (só para quem quiser)",
    "Noite em Shibuya (opcional)"
  ],
  # Correção editorial de resquícios da versão antiga de Odaiba no Dia 13 (2027-03-27) em mapa/pontos.json.
  [
    "Peixe ao amanhecer, água até o joelho e a baía acendendo",
    "teamLab Planets, Tsukiji e tarde em Ginza"
  ],
  [
    "Toyosu pela manhã, teamLab Planets com horário marcado e tarde em Odaiba, com vista da Ponte Arco-Íris iluminada a partir da praia. A Yurikamome é elevada, sem condutor, com elevadores nas estações e vista frontal na primeira fila.",
    "teamLab Planets às 09:00 com horário marcado, visita opcional ao mercado de Toyosu, almoço no Tsukiji e tarde entre Kabukiza (opcional) e o calçadão de Ginza. A Yurikamome liga Toyosu a Shin-Toyosu e Shijo-mae em linha elevada com elevadores nas estações."
  ],
  [
    "🛒 Gunpla e brinquedos japoneses",
    "Lembranças de kabuki e gravuras no Kobikicho Hiroba, no subsolo"
  ],
  [
    "Uniqlo, GU e papelaria no mesmo prédio, com preço de loja japonesa.",
    "Doces japoneses, chás e café no subsolo do teatro, com entrada livre"
  ],
  [
    "O Unicorn Gundam de 20 metros foi retirado em 31/08/2026 após quase nove anos. Conferir o que haverá na Praça do Festival, no 2º andar, antes da visita. A Gundam Base permanece no 7º andar e pode controlar a entrada por sorteio no local; consultar a senha ao chegar. O prédio abre 10:00–21:00.",
    "A plateia de um ato fica no 4º andar, com entrada à esquerda da fachada e acesso sem carrinho. Os cerca de 70 lugares marcados abrem online ao meio-dia da véspera, com limite de 4 ingressos por pessoa, e cerca de 20 lugares livres saem no dia. Quem optar por aguardar encontra lojas, doces e café com entrada livre no Kobikicho Hiroba, no subsolo."
  ],
  [
    "O pôr do sol de 27/03 ocorre às 17:58. Chegar por volta das 17:15 e ver a ponte iluminada da praia, gratuita e plana. Até 31 de março, o calçadão da ponte abre 10:00–18:00, última entrada 17:30; a travessia leva cerca de 30 min. Manter a observação da praia neste horário. Levar agasalhos e mantas para o vento após escurecer.",
    "A Chuo-dori fecha aos carros no sábado das 12:00 às 17:00, de outubro a março, e o calçadão é cancelado se chover. Itoya, Uniqlo e Muji funcionam até 20:00, e o Ginza Six até 20:30, com elevadores e fraldários. Na volta, embarcar em Higashi-ginza pela Toei Asakusa até Higashi-nihombashi, seguir pela passagem interna a Bakuro-yokoyama e tomar a Toei Shinjuku até Ojima (¥220)."
  ],
  [
    "Retirando Odaiba, a Yurikamome custa ¥190 em cada trecho, Toyosu → Shijo-mae e Shin-Toyosu → Toyosu: ¥380, abaixo do passe de ¥820. Usar cartão IC. O segundo trecho pode ser substituído por 1 km a pé pela margem plana do canal, conforme o ritmo do grupo após o teamLab.",
    "Os dois trechos previstos na Yurikamome (Toyosu → Shin-Toyosu e Shijo-mae → Toyosu) custam ¥190 cada, somando ¥380 no cartão IC, abaixo do passe de ¥820. Quem pular o mercado de Toyosu retorna de Shin-Toyosu pelo mesmo valor."
  ],
  [
    "Usar cartão IC nesta rota. Yurikamome: ¥189 Toyosu → Shijo-mae, ¥251 Shin-Toyosu → Telecom Center e cerca de ¥330 Daiba → Shimbashi, total aproximado de ¥770, abaixo do passe de ¥820. Reavaliar se incluir uma quarta parada, como Small Worlds em Ariake. Criança de 1 a 6 anos viaja gratuitamente, até duas por adulto pagante; os três bebês se enquadram.",
    "Usar cartão IC nesta rota. Os dois trechos previstos na Yurikamome (Toyosu → Shin-Toyosu e Shijo-mae → Toyosu) custam ¥190 cada, somando ¥380, abaixo do passe de ¥820. Criança de 1 a 6 anos viaja gratuitamente, até duas por adulto pagante; os três bebês se enquadram."
  ]
])

def limpar_textos(valor):
    if isinstance(valor, str):
        for antes, depois in TROCAS:
            valor = valor.replace(antes, depois)
        return valor
    if isinstance(valor, list):
        return [limpar_textos(v) for v in valor]
    if isinstance(valor, dict):
        return {k: limpar_textos(v) for k, v in valor.items()}
    return valor


# Em texto corrido a cidade é Tóquio. "Tokyo" fica nos nomes próprios, como Tokyo Skytree.
GRAFIA = (
    ('Estação de Tokyo', 'Estação de Tóquio'),
    ('Museu Nacional de Tokyo', 'Museu Nacional de Tóquio'),
    ('→ Tokyo', '→ Tóquio'),
    ('Tokyo →', 'Tóquio →'),
    ('Tokyo / Ojima', 'Tóquio / Ojima'),
    ('sentido Tokyo', 'sentido Tóquio'),
    ('Ryokan — deixar as malas', 'Malas no ryokan'),
)
RELOGIO = ('hora', 'fim', 'nasce', 'poe')       # campos que o código lê como 08:30
NOMES = ('nome', 'titulo', 'ativ')              # 'ativ' liga a parada ao nome da atividade
TRAJETOS = {
    'KIX → Tengachaya e check-in': 'Do KIX a Tengachaya e check-in',
    'Transfer Osaka → Kyoto pela Keihan': 'De Osaka a Kyoto pela Keihan',
    'Shinkansen Kyoto → Mishima': 'Shinkansen de Kyoto a Mishima',
    'Transfer: ônibus Mishima → Kawaguchiko': 'Ônibus de Mishima a Kawaguchiko',
    'Transfer: Kawaguchiko → Tóquio, de ônibus': 'Ônibus de Kawaguchiko a Shinjuku',
    'Shinjuku → Ojima e check-in': 'De Shinjuku a Ojima e check-in',
    'Shinkansen Nozomi Tóquio → Shin-Osaka': 'Shinkansen Nozomi de Tóquio a Shin-Osaka',
    'Shin-Osaka → GRAND PIA 2 e check-in': 'De Shin-Osaka ao GRAND PIA 2 e check-in',
    'Transfer Bentencho → Aeroporto KIX': 'De Bentencho ao aeroporto KIX',
    'Voo LA 5306: KIX 18:55 → Doha': 'Voo LA 5306 para Doha, às 18h55',
}


def grafar(valor, chave=''):
    """Última passada nos textos dos dias, depois de todas as camadas: 08:30 vira 8h30, 19:00 vira 19h."""
    if isinstance(valor, str):
        if chave in RELOGIO:
            return valor
        for antes, depois in GRAFIA:
            valor = valor.replace(antes, depois)
        if chave in NOMES:
            valor = TRAJETOS.get(valor, valor).replace(' — ', ', ')
        return re.sub(r'(?<![\d:])([01]?\d|2[0-4]):([0-5]\d)(?!:?\d)',
                      lambda m: '%dh%s' % (int(m.group(1)), '' if m.group(2) == '00' else m.group(2)), valor)
    if isinstance(valor, list):
        return [grafar(v, chave) for v in valor]
    if isinstance(valor, dict):
        return {k: grafar(v, k) for k, v in valor.items()}
    return valor


NOTAS = {
    1: ('20–22/03: fim de semana prolongado', 'O equinócio é domingo 21/03 e o feriado compensatório é segunda 22/03. Os passeios de Kyoto ocorrem em 19–21/03, e o transfer para Kawaguchiko em 22/03. Escolher o ônibus de Mishima antes do trem; venda padrão JR em 22/02 às 10h do Japão = 21/02 às 22h de Fortaleza, sujeita às regras do produto.'),
    2: ('KYOTO: passeios e dia livre', '18/03 fica livre após o transfer e o check-in. Em 19/03: templos, Nishiki e Gion. Em 20/03: Arashiyama, Tenryū-ji, Monkey Park, Ryōan-ji, Kinkaku-ji, Nijō e Biovortex. Em 21/03: Fushimi Inari e circuito leste.'),
    3: ('OSAKA: passeios e saída para o aeroporto', 'Os passeios de Kuromon, Namba Yasaka, Kaiyukan, Tempozan, Nakazakicho e Umeda ocorrem em 16/03. Sumô em 17/03. Compras em 31/03. O dia 01/04 fica livre até o checkout e o transfer para o aeroporto.'),
    4: ('OSAKA AMAZING PASS: conferir 16–17/03', 'Umeda fica em 16/03, e castelo/Shitennoji em 17/03. Comparar o passe com as atrações e os deslocamentos dessas duas datas consecutivas. Conferir preços, cobertura e regras de 2027 antes da compra.'),
    7: ('COM BEBÊ: acessibilidade e carrinhos', 'Conferir acessibilidade e regras de carrinhos em cada local; manter canguru para as visitas que o exigem. O Kaiyukan não empresta carrinhos. Em 18/03, o tempo após o check-in fica livre. Em 01/04, há tempo livre até a saída ao aeroporto.'),
    8: ('KYOTO: transporte com três carrinhos', 'A base é o Laon em Gion. Conferir elevadores, horários e tarifas nos acessos por Keihan, Hankyu e JR. Lotação e trânsito podem ampliar o tempo estimado, especialmente em 20–22/03. Ao cotar táxis ou van, informar 13 pessoas, idades das crianças, três carrinhos e volume das malas. Preços por carro ou volume ficam separados do custo por adulto.'),
    10: ('HOSPEDAGENS: reservas e serviços', 'As datas, valores e endereços estão na Logística. Conferir a política da tarifa do Laon e o comprovante da estadia em Tóquio. Organizar malas, carrinhos, códigos de acesso e guarda-volumes. Os acessos de Gion e Bentencho têm tarifas e horários a conferir.'),
    12: ('ATRAÇÕES: datas e ingressos', 'Sumô em 17/03, Biovortex em 20/03, DisneySea em 24/03, Planets em 27/03 e Shibuya Sky em 29/03. Transfer a Kyoto em 18/03; Shinkansen Tóquio → Osaka em 30/03; compras em 31/03. Os dias 18/03 e 01/04 têm períodos livres. Conferir a compra dos ingressos nas reservas e nos comprovantes.'),
    13: ('SAKURA: acompanhar a previsão', 'Acompanhar as previsões de floração e do tempo para o fim de março e o início de abril de 2027. Escolher as visitas aos parques com as atualizações próximas da viagem.'),
    14: ('ORÇAMENTO: referências e valores a cotar', 'Alimentação no cenário médio: ¥6.000 × 18 dias = ¥108.000, cerca de R$3.564 por adulto ao câmbio de planejamento de R$0,033/iene. A alimentação dos bebês depende das necessidades de cada família. Os valores de hospedagem estão na Logística; o Laon tem conversão aproximada em reais, e Tóquio usa uma referência a reconferir. Faltam tarifas de alguns acessos, guarda-volumes, seguro, internet, compras e extras. Confirmar preços de 2027 antes de fechar o orçamento.'),
}


ATRACOES_GRATUITAS = (
    'namba yasaka jinja',
    'higashi e nishi honganji',
    'gion: hanami-koji + shirakawa canal',
    'santuário yasaka',
    'arashiyama — floresta de bambu',
    'fushimi inari taisha',
    'caminho dos filósofos',
    'oishi park',
    'pagode chureito',
    'observatório do governo',
    'sensoji',
    'sumida park',
    'ueno park',
    'meiji jingu + yoyogi park',
    'shibuya crossing',
    'parque umekita',
    'gramado tenshiba',
    'canal shirakawa',
    'heian jingu',
    'portão sanmon',
    'parque maruyama',
)


def _eh_atracao_gratuita(nome):
    baixo = (nome or '').lower()
    return any(termo in baixo for termo in ATRACOES_GRATUITAS)


def _normalizar_ingressos(dados):
    for dia in dados.get('dias', []):
        for a in dia.get('atividades', []):
            ing = a.get('ingresso')
            if isinstance(ing, (int, float)) and not isinstance(ing, bool) and ing > 0:
                a['ingresso'] = ing
                a['ingressoGratis'] = False
            elif _eh_atracao_gratuita(a.get('nome', '')):
                a['ingresso'] = 0
                a['ingressoGratis'] = True
            else:
                a['ingresso'] = None
                a['ingressoGratis'] = False


def preparar(dados):
    dados = limpar_textos(copy.deepcopy(dados))
    _normalizar_ingressos(dados)
    for nota in dados.get('notas', []):
        atual = NOTAS.get(int(nota['n']))
        if atual:
            nota['titulo'], nota['texto'] = atual
        if int(nota['n']) == 11:
            nota['titulo'] = 'DOHA E GRU: conexões e documentos'
    for nota in dados.get('voosNotas', []):
        if nota.get('titulo') == 'REMARCAÇÃO CONFIRMADA PARA AS 13 PESSOAS':
            nota['titulo'] = 'VOOS CONFIRMADOS PARA AS 13 PESSOAS'
            nota['texto'] = 'Seis trechos via Guarulhos e Doha. Os quatro trechos internacionais são operados pela Qatar. Conferir os horários locais abaixo e as notificações da companhia até o embarque.'
        if nota.get('titulo', '').startswith('IDA —'):
            nota['texto'] = '41h10 entre a saída de Fortaleza e a chegada a Kansai: 26h15 voando e 14h55 nas conexões. A espera em GRU é de 11h25 em 13/03, com embarque internacional de madrugada. Avaliar descanso/day use e apresentação até 23h10 de 13/03.'
        if nota.get('titulo', '').startswith('VOLTA —'):
            nota['texto'] = '34h entre aeroportos, com 29h45 voando e 4h15 em conexões. Chegada a Guarulhos às 10h35 de 02/04 e saída do doméstico às 13h30. Chegada a Fortaleza às 16h55.'
        if nota.get('titulo') == 'DOCUMENTAÇÃO DA NOVA ROTA':
            nota['titulo'] = 'DOCUMENTOS DA VIAGEM'
        if 'HOSPEDAGENS:' in nota.get('titulo', ''):
            nota['titulo'] = 'HOSPEDAGENS E SERVIÇOS'
            nota['texto'] = 'As datas e os valores das estadias estão abaixo. Conferir a política da tarifa do Laon, os serviços para os bebês e o guarda-volumes do GRAND PIA 2. Seguro e internet devem cobrir as datas da viagem.'
    h = dados.get('hospedagem', {}).get('a', [])
    if h:
        h[0]['status'] = 'Reserva confirmada. %s noites.' % h[0]['noites']
        h[0]['valorPeriodo'] = 'grupo'
    if len(h) > 4:
        h[4]['valorPeriodo'] = 'grupo · pago integral'
    if len(h) > 3:
        h[3]['status'] = 'Reconferir valor e ocupação no comprovante da estadia.'
    if len(h) > 2:
        h[2]['status'] = 'Confirmada, quatro quartos. Cancelamento gratuito; conferir o prazo na reserva.'
    return dados
