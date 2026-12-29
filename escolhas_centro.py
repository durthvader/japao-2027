"""Opções do grupo em Kyoto e no lago Kawaguchi, de 18 a 23 de março."""


def opcoes(n, universal):
    return {
        4: [
            dict(id='galerias', nome='Trocar o Samurai Ninja Museum pelas galerias', alt=2,
                 texto='Das 12h25 às 13h15, o grupo percorre Teramachi e Shinkyogoku. A troca poupa ¥2.970 por adulto.'),
            dict(id='gion', nome='Gion e Laon Inn', alt=0, grupo='tarde',
                 texto='Depois do almoço, dá para conhecer os cafés da Shijo e fazer o check-in às 15h. Kiyomizu-dera e as ladeiras ficam de fora. A visita ao templo também está disponível nas opções de 21/03.'),
            dict(id='nacional', nome='Visitar o Museu Nacional de Kyoto', alt=1, grupo='tarde',
                 texto='Se chover, troquem Kiyomizu-dera e as ladeiras por uma visita à coleção do museu. O grupo volta ao hotel antes do passeio pelo canal.'),
        ],
        5: [
            dict(id='nishi', nome='Visitar só o Nishi Honganji', alt=1, grupo='almoco',
                 texto='Pulem o Higashi Honganji e almocem às 11h30 na Estação de Kyoto. A tarde começa às 13h35 como no roteiro principal.'),
            dict(id='torre', nome='Subir à Torre de Kyoto', alt=2, grupo='almoco',
                 texto='Pulem o Higashi Honganji, almocem às 11h30 e subam ao mirante das 12h30 às 13h10. Adultos pagam ¥1.000.'),
            dict(id='nacional', nome='Visitar o Museu Nacional e as galerias', alt=3, grupo='gion', conflitos=['torre', 'nishi'],
                 texto='Se chover, troquem os Honganji pelo Museu Nacional e a caminhada em Gion pelas galerias cobertas. O jantar em Pontocho continua às 19h10.'),
            dict(id='otani', nome='Conhecer o Ōtani Sobyō', alt=5, grupo='gion',
                 texto='Entrem no mausoléu às 16h40, antes do fechamento às 17h. A passagem pelo parque Maruyama fica mais curta.'),
            dict(id='kodaiji', nome='Visitar o Kōdai-ji de dia', alt=4, grupo='gion',
                 texto='Se a iluminação ainda não começou, vão do Kennin-ji ao Kōdai-ji às 16h25. A Hanami-koji fica para o caminho do jantar.'),
            dict(id='nijo', nome='Voltar ao Castelo Nijō para a iluminação', alt=0, grupo='gion',
                 texto='Substituam Kōdai-ji e Yasaka pela abertura do Kyoto Kōgen às 18h. Comprem o ingresso separado e combinem o jantar para as 20h antes de trocar.'),
        ],
        6: [
            dict(id='sem-macacos', nome='Rua principal de Arashiyama', alt=0, grupo='arashiyama',
                 texto='Depois do Tenryū-ji, vocês podem conhecer as lojas perto da estação Randen. Sem a subida ao Monkey Park, a economia é de ¥800 por adulto.'),
            dict(id='sagano', nome='Trocar os macacos pelo Trem Romântico de Sagano', alt=1, grupo='arashiyama',
                 texto='Reservem os dois sentidos antes de escolher. O trem sai às 10h02 e volta às 10h56. Os dois trechos com assento marcado custam ¥3.000 por adulto.'),
            dict(id='okochi', nome='Visitar o jardim Ōkōchi Sansō', alt=2, grupo='arashiyama',
                 texto='Troquem o Monkey Park por 45 minutos no jardim junto ao bambuzal. Levem o canguru para os degraus.'),
            dict(id='adashino', nome='Ir ao Adashino Nenbutsu-ji', alt=5, grupo='arashiyama',
                 texto='Troquem o Monkey Park por uma caminhada até as estátuas de pedra e pela rua de Saga-Toriimoto. Contem com cerca de 4 km a pé, ida e volta.'),
            dict(id='manga', nome='Passar a tarde no Museu do Mangá', alt=4, grupo='arashiyama',
                 texto='Com chuva, pulem a trilha dos macacos e os três templos da tarde. O grupo almoça em Arashiyama e mantém o teamLab às 17h.'),
        ],
        7: [
            dict(id='sem-tofukuji', nome='Pular o Tōfuku-ji', alt=5, grupo='manha',
                 texto='De Fushimi Inari, o grupo segue direto para o trem da Keihan. Assim dá para almoçar às 11h15 perto do Ginkaku-ji.'),
            dict(id='topo', nome='Subir ao topo do Inari-yama', alt=1, grupo='manha', conflitos=['kyocera'],
                 texto='Troquem o Tōfuku-ji pela subida ao Ichinomine. Sigam apenas com tempo seco e se todos puderem subir as escadas com os bebês no canguru.'),
            dict(id='kyocera', nome='Visitar o Museu de Arte Kyocera', alt=4, grupo='tarde',
                 texto='Com chuva, voltem do Okusha e troquem o canal e os templos da tarde pelo museu e pelas galerias. Confirmem a exposição de 21/03 antes de escolher.'),
            dict(id='kiyomizu', nome='Visitar Kiyomizu-dera e as ladeiras', alt=0, grupo='tarde',
                 texto='Se deixaram Kiyomizu-dera de fora em 18/03, visitem o templo depois do Nanzen-ji. Saem Heian Jingu, Chion-in e as compras.'),
            dict(id='eikando', nome='Visitar o Eikan-dō', alt=2, grupo='tarde',
                 texto='Troquem o Heian Jingu pelo templo à beira do canal. A visita dura 45 minutos, antes do Nanzen-ji.'),
            dict(id='compras', nome='Ir do Nanzen-ji direto às compras', alt=3, grupo='tarde',
                 texto='O metrô substitui a caminhada pelo Heian Jingu e pelo Chion-in. As compras começam às 15h20.'),
        ],
        8: [
            dict(id='kubota', nome='Visitar o Museu Itchiku Kubota', alt=0, grupo='lago',
                 texto='Se o Fuji estiver encoberto, desçam da linha vermelha antes do Oishi Park e vejam os quimonos de Kubota. O hotel fica a 400 m do museu.'),
            dict(id='hotel', nome='Ir do almoço direto ao La Vista', alt=3, grupo='lago',
                 texto='Se o ônibus de Mishima atrasar, pulem o Oishi Park. O grupo segue da estação direto ao hotel e faz o check-in a partir das 15h.'),
            dict(id='barco', nome='Ir de barco ao Oishi Park', alt=5, grupo='lago',
                 texto='Troquem o ônibus da ida pela travessia das 13h15. Confiram a operação e os lugares para 13 pessoas antes de sair para o píer.'),
            dict(id='asama', nome='Visitar o santuário Kawaguchi Asama', alt=2,
                 texto='Entre o check-in e o jantar, caminhem até os sete cedros. O grupo fica na parte baixa do santuário e deixa o banho termal para depois do jantar.'),
        ],
        9: [
            dict(id='lago', nome='Lago Kawaguchi e píer Funatsu', grupo='manha',
                 texto='Depois do teleférico, dá para caminhar à beira do lago. Sem a ida ao pagode, vocês evitam 398 degraus e economizam ¥620 de trem por adulto. O ônibus sai às 14h30.'),
            dict(id='appare', nome='Trocar o pagode pelo barco Appare', alt=0, grupo='manha',
                 texto='Depois do teleférico, deem uma volta de 20 minutos no lago. O passeio custa ¥1.000 por adulto. O ônibus das 14h30 continua no roteiro.'),
            dict(id='asama', nome='Trocar o pagode pelo santuário Kawaguchi Asama', alt=1, grupo='manha',
                 texto='Se os sete cedros ficaram de fora em 22/03, vão de ônibus e a pé depois do teleférico. Confiram os dois horários antes de seguir. O grupo precisa voltar à estação até as 13h.'),
            dict(id='patrimonio', nome='Conhecer o Centro do Patrimônio Mundial do Fuji', alt=4, grupo='manha',
                 texto='Se o tempo fechar, troquem o teleférico e o pagode pela exposição coberta. O grupo volta à estação para almoçar antes do ônibus das 14h30.'),
            dict(id='gotemba', nome='Fazer compras no Gotemba Premium Outlets', alt=5, grupo='manha',
                 texto='Depois do teleférico, troquem o pagode e o ônibus direto por duas viagens com reserva. Confirmem as 13 vagas nos dois trechos e a entrega das malas em Ojima antes de alterar as passagens.'),
        ],
    }.get(n, [])


def aplicar(n, ativas, r, universal):
    if ativas:
        {4: _chegada, 5: _castelo, 6: _arashiyama, 7: _inari,
         8: _kawaguchiko, 9: _partida}[n](ativas, r)


def _onibus(r, *args):
    return dict(r.trem(*args), modo='onibus')


def _chegada(ativas, r):
    lojas = 'galerias' in ativas
    ultimo = 'lojas' if lojas else 'sj'
    if lojas:
        visita = r.visita('lojas', 2, 'Teramachi e Shinkyogoku', '12:25', '13:15', 'compras',
                          ponto=dict(lat=35.005, lng=135.7673, gmaps='Shinkyogoku Shopping Street, Kyoto'),
                          foto='2027-03-19-shinkyogoku', area='Nakagyo', bebe='CARRINHO OK',
                          obs='Entrem na galeria na ponta leste do mercado. Percorram a Shinkyogoku e voltem pela Teramachi, paralela a ela.')
        r.trecho('nk', 'b1', [visita], [
            r.pe('nk', 'lojas', 0.4, 8, 'Sigam em direção à ponta leste do mercado.'),
            r.pe('lojas', 'b1', 0.7, 15, 'Na Shijo, sigam para oeste até o ponto ao lado da Daimaru.')])
    programa = 'as galerias cobertas' if lojas else 'o Samurai Ninja Museum'
    final = 'Kiyomizu-dera e as ladeiras de Sannenzaka e Ninenzaka'
    if 'gion' in ativas:
        lanche = r.visita('lanche', None, 'Shijo, em Gion', '13:50', '14:45', 'comida',
                          ponto=dict(lat=35.0034, lng=135.7733, gmaps='Shijo Nawate, Kyoto'),
                          foto='lg', area='Gion', ingresso=None,
                          obs='Perto da esquina da Shijo com a Nawate-dori há cafés a poucos minutos do hotel. Se for hora do lanche dos bebês, vale conferir onde cabem os carrinhos.')
        lanche['fotonota'] = 'Nawate-dori, perto da hospedagem'
        r.trecho(ultimo, 'p3', [lanche], [r.pe(ultimo, 'lanche', 1.2, 25, 'Atravessem a ponte Shijo-Ohashi.'), r.pe('lanche', 'p3', 0.2, 4)])
        r.hora('p3', '15:00', '17:15')
        r.a('p3')['nome'] = 'Laon Inn Gion Nawate'
        r.a('p3')['obs'] += ' O check-in começa às 15h. A saída para o canal Shirakawa está prevista para as 17h15.'
        final = 'cafés da Shijo e check-in no Laon Inn às 15h'
    elif 'nacional' in ativas:
        museu = r.visita('mn', 1, 'Museu Nacional de Kyoto', '14:15', '16:00', 'museu',
                         area='Higashiyama', ingresso=700, horario='9h30 às 17h', bebe='CARRINHO OK',
                         obs='A exposição da coleção do museu vai até 22/03. Escolham as salas de maior interesse no mapa da entrada. Há elevador e fraldário.')
        r.trecho(ultimo, 'p3', [
            r.estacao('ida', 'Gion-Shijo (Keihan)', 35.003, 135.7722),
            r.estacao('sh', 'Shichijo (Keihan)', 34.9891, 135.7678), museu,
            r.estacao('ret', 'Shichijo (Keihan)', 34.9891, 135.7678),
            r.estacao('volta', 'Gion-Shijo (Keihan)', 35.003, 135.7722)], [
                r.pe(ultimo, 'ida', 1, 18), r.trem('ida', 'sh', 1.6, 4, 180, 'Keihan'),
                r.pe('sh', 'mn', 0.6, 13, 'Subam a Shichijo até a bilheteria do museu.'),
                r.pe('mn', 'ret', 0.6, 10), r.trem('ret', 'volta', 1.6, 4, 180, 'Keihan'),
                r.pe('volta', 'p3', 0.3, 5)])
        r.hora('p3', '16:40', '17:20')
        final = 'Museu Nacional de Kyoto'
    r.g['titulo'] = 'Chegada a Kyoto, Nishiki e Gion'
    r.g['resumo'] = f'Deixem as malas no Laon Inn. Depois do almoço no Nishiki, visitem {programa}. À tarde, {final}. Às 17h30, caminhem pelo canal Shirakawa.'


def _castelo(ativas, r):
    meio = 'os dois Honganji e almoço na Estação de Kyoto'
    if ativas & {'nishi', 'torre'}:
        r.trecho('p3', 'al', [], [r.pe('p3', 'al', 1.1, 20, 'Sigam pela Horikawa e entrem na estação pelo lado norte.')])
        r.hora('al', '11:30', '12:25' if 'torre' in ativas else '13:15')
        meio = 'Nishi Honganji e almoço às 11h30'
        if 'torre' in ativas:
            torre = r.visita('torre', 2, 'Torre de Kyoto', '12:30', '13:10', 'monumento',
                             area='Kyoto Station', ingresso=1000, horario='10h às 21h',
                             obs='O mirante fica a 100 m de altura. Comprem os bilhetes no térreo. O ingresso custa ¥800 no ensino médio e ¥700 no fundamental.')
            r.trecho('al', 'e6', [torre], [
                r.pe('al', 'torre', 0.3, 5, 'A torre fica em frente à saída norte.'),
                _onibus(r, 'torre', 'e6', 2.1, 18, 230, 'Ônibus 206 ou 208', 'Voltem ao terminal em frente à estação e desçam em Hakubutsukan-Sanjusangendo-mae.')])
            meio += ' antes da Torre de Kyoto'
    noite = 'parque Maruyama, Kōdai-ji e Yasaka'
    if 'nacional' in ativas:
        museu = r.visita('mn', 3, 'Museu Nacional de Kyoto', '12:25', '13:35', 'museu',
                         area='Higashiyama', ingresso=700, horario='9h30 às 20h às sextas', bebe='CARRINHO OK',
                         obs='A exposição da coleção vai até 22/03. Escolham as salas no mapa da entrada. Há elevador e fraldário.')
        lojas = r.visita('lojas', None, 'Galerias Teramachi e Shinkyogoku', '16:35', '18:45', 'compras',
                         ponto=dict(lat=35.005, lng=135.7673, gmaps='Shinkyogoku Shopping Street, Kyoto'),
                         foto='2027-03-19-shinkyogoku', area='Nakagyo', bebe='CARRINHO OK',
                         obs='Na Teramachi, procurem chá e papelaria. A Shinkyogoku, paralela a ela, tem roupas e lembranças. No fim das compras, sigam para a ponte Shijo-Ohashi.')
        r.hora('al', '11:00', '12:00')
        r.hora('e6', '12:20')
        r.hora('p4', '13:45', '14:35')
        r.trecho('nj', 'al', [r.estacao('nij', 'Nijojo-mae', 35.01189, 135.75028),
                              r.estacao('oike', 'Karasuma Oike', 35.0103, 135.7595),
                              r.estacao('ky', 'Kyoto (metrô Karasuma)', 34.98577, 135.75857)], [
            r.pe('nj', 'nij', 0.3, 5), r.trem('nij', 'oike', 1, 2, 260, 'Metrô Tozai'),
            r.trem('oike', 'ky', 2.7, 6, 0, 'Metrô Karasuma', 'Troquem para a linha Karasuma no sentido Takeda. A mesma passagem vale até Kyoto.'),
            r.pe('ky', 'al', 0.3, 7, 'Usem o elevador para chegar aos restaurantes da estação.')])
        r.trecho('e6', 'p4', [museu], [r.pe('e6', 'mn', 0.2, 4), r.pe('mn', 'p4', 0.3, 6, 'Atravessem a rua até a bilheteria.')])
        r.trecho('kn', 'e9', [lojas], [r.pe('kn', 'lojas', 1.2, 23, 'Atravessem o rio pela ponte Shijo-Ohashi.'), r.pe('lojas', 'e9', 0.6, 12)])
        meio = 'almoço na Estação de Kyoto às 11h e Museu Nacional às 12h25'
        noite = 'compras nas galerias cobertas de Teramachi e Shinkyogoku'
    if 'otani' in ativas:
        ot = r.visita('ot', 5, 'Ōtani Sobyō', '16:40', '16:55', 'templo',
                      area='Higashiyama', horario='até as 17h',
                      obs='O mausoléu fica na encosta acima do parque. Confiram a hora no portão e voltem ao jardim antes de fecharem a entrada.')
        r.hora('p7', '16:10', '16:20')
        r.hora('my', '17:00', '17:15')
        r.trecho('p7', 'my', [ot], [r.pe('p7', 'ot', 1.1, 20, 'Atravessem o Yasaka rumo à encosta.'), r.pe('ot', 'my', 0.3, 5)])
        noite = 'Ōtani Sobyō, parque Maruyama, Kōdai-ji e Yasaka'
    if 'kodaiji' in ativas:
        kd = r.visita('kd-dia', 4, 'Kōdai-ji à tarde', '16:25', '17:10', 'templo',
                      ponto=r.p('kd'), area='Higashiyama', ingresso=800, horario='entrada até as 17h',
                      obs='Façam a visita com luz natural. Passem pelo jardim de areia, pelo lago e pelo bosque de bambu.')
        r.hora('my', '17:20', '17:55')
        r.hora('p8', '18:05', '18:25')
        r.hora('p7', '18:35', '18:55')
        r.a('p7')['obs'] = 'Caminhem pela rua de casas de chá até a Shijo. Usem a via pública e respeitem as placas de fotografia.'
        r.a('p8')['obs'] = 'Vejam as lanternas do palco e saiam pelo portão vermelho da Shijo.'
        r.trecho('kn', 'e9', [kd, r.p('my'), r.p('p8'), r.p('p7')], [
            r.pe('kn', 'kd-dia', 0.9, 18), r.pe('kd-dia', 'my', 0.6, 10),
            r.pe('my', 'p8', 0.4, 8), r.pe('p8', 'p7', 0.5, 10), r.pe('p7', 'e9', 0.5, 10)])
        noite = 'Kōdai-ji às 16h25, parque Maruyama, Yasaka e Hanami-koji'
    if 'nijo' in ativas:
        luz = r.visita('luz', 0, 'Kyoto Kōgen no Castelo Nijō', '18:00', '19:10', 'espetaculo',
                       ponto=r.p('nj'), area='Nijō', ingresso=None, horario='18h às 22h',
                       obs='O ingresso da manhã vale apenas para a visita diurna. Confiram a venda no fim de janeiro. O preço da noite ainda fica fora do total.')
        r.trecho('my', 'e9', [r.estacao('san', 'Sanjo Keihan', 35.0092, 135.7723),
                             r.estacao('nij', 'Nijojo-mae', 35.01189, 135.75028), luz,
                             r.estacao('nij2', 'Nijojo-mae', 35.01189, 135.75028),
                             r.estacao('san2', 'Sanjo Keihan', 35.0092, 135.7723)], [
            r.pe('my', 'san', 1.3, 23), r.trem('san', 'nij', 2, 5, 220, 'Metrô Tozai'),
            r.pe('nij', 'luz', 0.3, 5), r.pe('luz', 'nij2', 0.3, 5),
            r.trem('nij2', 'san2', 2, 5, 220, 'Metrô Tozai'), r.pe('san2', 'e9', 0.9, 16)])
        r.hora('e9', '20:00', '21:30')
        r.hora('fim', '21:40')
        r.p('e9')['alerta'] = 'Confirmem a mesa para as 20h. Mudar o roteiro não altera a reserva.'
        for compra in r.d['compras'].get('e9', []):
            compra['hora'] = '20:00'
        if 'kd' in r.d['compras']:
            r.d['compras']['luz'] = r.d['compras'].pop('kd')
        noite = 'parque Maruyama e volta a Nijō às 18h'
    r.g['titulo'] = 'Nijō, templos de Kyoto e jantar em Pontocho'
    jantar = '20h' if 'nijo' in ativas else '19h10'
    r.g['resumo'] = f'Castelo Nijō na abertura, {meio}. Depois do Sanjūsangen-dō e do Kennin-ji, {noite}. Jantar em Pontocho às {jantar}.'


def _arashiyama(ativas, r):
    manha = 'lojas da rua principal de Arashiyama'
    tarde = 'Ninna-ji, Ryōan-ji e Kinkaku-ji'
    if 'sagano' in ativas:
        trem = r.visita('sagano', 1, 'Trem Romântico de Sagano', '09:40', '10:56', 'passeio',
                        area='Arashiyama', ingresso=3000, horario='ida às 10h02 e volta às 10h30',
                        bebe='CANGURU', terreno='Dobrem os carrinhos antes do embarque. Há cinco minutos para a troca em Kameoka.',
                        obs='Saiam de Torokko Saga no Sagano 3 e voltem de Torokko Kameoka no Sagano 4. Comprem os bilhetes separados e tentem escolher os mesmos lugares. Em março de 2027, cada trecho custa ¥880 mais ¥620 pelo assento marcado. Confiram os horários ao reservar.')
        r.hora('p2', '08:30', '09:15')
        r.trecho('p2', 'e3', [trem], [
            r.pe('p2', 'sagano', 1.1, 22, 'Sigam para Torokko Saga, ao lado da estação JR Saga-Arashiyama.'),
            r.pe('sagano', 'e3', 0.9, 18, 'Voltem à rua principal para o almoço.')])
        manha = 'passeio de trem pela garganta do rio Hozu'
    elif 'okochi' in ativas:
        jardim = r.visita('ok', 2, 'Jardim Ōkōchi Sansō', '09:40', '10:25', 'parque',
                          area='Arashiyama', ingresso=1000, horario='9h às 17h', bebe='CANGURU',
                          terreno='O caminho tem pedras e degraus. Perguntem na entrada onde deixar os carrinhos.',
                          obs='No fim do bambuzal fica a antiga casa de um ator do cinema mudo. A entrada inclui chá e um doce. Na descida, passem pelas lojas da rua principal.')
        r.trecho('p2', 'e3', [jardim], [
            r.pe('p2', 'ok', 0.5, 12, 'Saiam pelo portão norte e sigam pelo bambuzal.'),
            r.pe('ok', 'e3', 1.2, 25, 'Desçam rumo à rua principal de Arashiyama.')])
        manha = 'chá no jardim Ōkōchi Sansō'
    elif 'adashino' in ativas:
        templo = r.visita('ad', 5, 'Adashino Nenbutsu-ji', '10:00', '10:40', 'templo',
                          area='Saga-Toriimoto', ingresso=500, horario='9h às 16h30', bebe='CANGURU',
                          terreno='A rua de Saga-Toriimoto sobe aos poucos. Há degraus no templo.',
                          obs='Passem pelas casas tradicionais até o templo das estátuas de pedra. Comecem a volta até as 10h40 para almoçar antes do bonde.')
        r.trecho('p2', 'e3', [templo], [
            r.pe('p2', 'ad', 1.8, 35, 'Saiam pelo portão norte e sigam até Saga-Toriimoto.'),
            r.pe('ad', 'e3', 2.1, 40, 'Voltem pela rua principal até o centro de Arashiyama.')])
        manha = 'caminhada até o Adashino Nenbutsu-ji'
    else:
        rua = r.visita('rua', None, 'Lojas da rua principal de Arashiyama', '09:45', '10:50', 'compras',
                       ponto=r.p('e4'), foto='e3', area='Arashiyama', bebe='CARRINHO OK',
                       obs='Na estação Randen, dá para ver as colunas de tecido do Kimono Forest. Na rua principal há lojas de chá, doces e lembranças.')
        r.trecho('p2', 'e3', [rua], [r.pe('p2', 'rua', 0.5, 10, 'Saiam pelo portão principal.'), r.pe('rua', 'e3', 0.4, 6)])
        r.hora('e3', '11:00', '12:15')
        r.p('e3')['texto'] = 'Escolham um restaurante na rua principal. Se já tiverem reserva no Shigetsu para as 11h25, almocem no próprio Tenryū-ji.'
    if 'manga' in ativas:
        museu = r.visita('mm', 4, 'Museu Internacional do Mangá', '13:15', '15:45', 'museu',
                         area='Karasuma Oike', ingresso=1200, horario='10h às 17h, entrada até as 16h30',
                         obs='O museu ocupa uma antiga escola. Percorram as salas de exposição e procurem as traduções de mangás na seção internacional.')
        r.trecho('e3', 'p7', [
            r.estacao('saga', 'Saga-Arashiyama (JR)', 35.01877, 135.6812),
            r.estacao('nij', 'Nijō (JR e metrô)', 35.0109, 135.7420),
            r.estacao('oike', 'Karasuma Oike', 35.0103, 135.7595), museu,
            r.estacao('oike2', 'Karasuma Oike', 35.0103, 135.7595), r.p('ky')], [
                r.pe('e3', 'saga', 0.9, 16), r.trem('saga', 'nij', 6.1, 10, 200, 'JR Sagano', 'Usem o trem para Kyoto e desçam em Nijō.'),
                r.trem('nij', 'oike', 2, 5, 220, 'Metrô Tozai'), r.pe('oike', 'mm', 0.2, 4),
                r.pe('mm', 'oike2', 0.2, 4), r.trem('oike2', 'ky', 2.7, 6, 220, 'Metrô Karasuma'),
                r.pe('ky', 'p7', 0.7, 12, 'A saída Hachijo East fica do lado do teamLab.')])
        r.a('p7')['obs'] = 'Usem o ingresso das 17h. A visita dura cerca de duas horas e inclui quatro andares de instalações interativas. Guardem os carrinhos onde a equipe indicar.'
        r.g['titulo'] = 'Arashiyama, Museu do Mangá e teamLab'
        tarde = 'Museu Internacional do Mangá'
    if 'okochi' in ativas:
        r.hora('e3', '11:10', '12:15')
    r.g['resumo'] = f'Bambuzal às 7h35, Tenryū-ji e {manha}. À tarde, {tarde}. O grupo chega ao teamLab para a sessão das 17h e janta no Avanti.'


def _inari(ativas, r):
    manha = 'Fushimi Inari e Tōfuku-ji'
    tarde = 'Nanzen-ji, Heian Jingu, Chion-in e compras nas galerias'
    if 'topo' in ativas:
        r.hora('p1', '06:55', '07:40')
        r.a('p1')['nome'] = 'Fushimi Inari até o mirante Yotsutsuji'
        r.a('p1')['obs'] = 'Subam pelos túneis de portais até o mirante. Confirmem se o grupo tem disposição para continuar antes de seguir para o cume.'
        r.p('p1')['must'][2] = 'Mirante Yotsutsuji, a meia altura'
        topo = r.visita('topo', 1, 'Ichinomine, o cume do Inari-yama', '08:20', '08:35', 'templo',
                        area='Fushimi', bebe='CANGURU', terreno='Há degraus na subida e na descida. Para levar os bebês até o cume, usem os cangurus.',
                        obs='O cume fica a 233 m de altitude, 195 m acima da entrada. Visitem o pequeno santuário e desçam pelo mirante até a estação da Keihan.')
        r.trecho('p1', 'e4', [topo, r.estacao('ret', 'Fushimi-Inari (Keihan)', 34.96846, 135.76915)], [
            r.pe('p1', 'topo', 1.9, 40, 'Sigam as placas para Ichinomine a partir de Yotsutsuji.'),
            r.pe('topo', 'ret', 3.2, 70, 'Voltem à entrada e sigam pela rua das barracas até a estação da Keihan.'),
            r.trem('ret', 'e4', 7, 25, 300, 'Keihan', 'Peguem o trem local até Demachiyanagi.')])
        r.hora('e4', '10:20')
        r.hora('e5', '10:35')
        r.hora('p2', '10:45', '11:50')
        manha = 'Subida ao cume do Inari-yama e trem para Demachiyanagi'
    if 'sem-tofukuji' in ativas:
        r.trecho('p1', 'e4', [r.estacao('ret', 'Fushimi-Inari (Keihan)', 34.96846, 135.76915)], [
            r.pe('p1', 'ret', 0.7, 12, 'Voltem pela rua das barracas.'),
            r.trem('ret', 'e4', 7, 25, 300, 'Keihan', 'Trem local no sentido Demachiyanagi. Confiram o horário na estação.')])
        r.hora('e4', '09:40')
        r.hora('e5', '09:50')
        r.hora('p2', '10:00', '11:00')
        r.hora('al', '11:15', '12:40')
        r.p('al')['texto'] = 'O Omen abre às 10h30 aos domingos. Para confirmar a mesa das 11h15, liguem para 075-771-8994. A caminhada pelo canal começa às 13h.'
        manha = 'Fushimi Inari e trem para Demachiyanagi'
    if 'kyocera' in ativas:
        r.a('p1')['obs'] = 'Percorram os túneis de portais até o Okusha. Voltem antes da escadaria e tomem o café da manhã na rua da estação.'
        r.p('p1')['must'] = [t for t in r.p('p1')['must'] if 'Yotsutsuji' not in t]
        r.p('al')['texto'] = 'O Omen serve udon e abre às 10h30 aos domingos e feriados. Liguem para 075-771-8994 e confirmem mesas para as 13 pessoas.'
        museu = r.visita('arte', 4, 'Museu de Arte Kyocera de Kyoto',
                         '13:15' if 'sem-tofukuji' in ativas else '13:35', '15:30', 'museu',
                         area='Okazaki', ingresso=730, horario='10h às 18h, entrada até as 17h30',
                         bebe='CARRINHO OK', terreno='Há elevador e sala para trocar os bebês.',
                         obs='Confiram a programação de 21/03 antes de sair. A temporada de inverno da coleção termina em 14/03. A estimativa de ¥730 é para a coleção do museu. Os preços das exposições temporárias variam.')
        museu['links'] = [['Programação do museu', 'https://kyotocity-kyocera.museum/en/exhibition']]
        r.trecho('al', 'tm', [r.estacao('gink', 'Ginkakuji-michi', 35.02724, 135.79145), museu,
                              r.estacao('hi', 'Higashiyama', 35.0092, 135.78),
                              r.estacao('sh', 'Kyoto Shiyakusho-mae', 35.011, 135.7683)], [
            r.pe('al', 'gink', 0.4, 8), _onibus(r, 'gink', 'arte', 2.7, 15, 230, 'Ônibus 5', 'Desçam em Okazaki Koen Bijutsukan Heian Jingu-mae.'),
            r.pe('arte', 'hi', 0.7, 12), r.trem('hi', 'sh', 1.2, 4, 220, 'Metrô Tozai'),
            r.pe('sh', 'tm', 0.7, 12, 'Sigam pela galeria Teramachi em direção à Shijo.')])
        r.g['resumo'] = f'{manha}. Depois do Ginkaku-ji e do almoço, visitem o Museu de Arte Kyocera. Às 16h20, façam compras nas galerias antes do jantar em Kawaramachi.'
        return
    if 'kiyomizu' in ativas:
        kz = r.visita('kz', 0, 'Kiyomizu-dera', '15:40', '16:35', 'templo', area='Higashiyama',
                      ingresso=500, horario='6h às 18h', bebe='CANGURU',
                      obs='Subam pela Matsubara-dori até a varanda de madeira. Se o trânsito atrasar a chegada, encurtem a parada nas lojas.')
        sn = r.visita('sn', None, 'Sannenzaka e Ninenzaka', '16:45', '17:25', 'compras',
                      ponto=dict(lat=34.99845, lng=135.78084, gmaps='Ninenzaka, Kyoto'), foto='2027-03-21-p6',
                      area='Higashiyama', bebe='CANGURU', terreno='Levem os bebês no canguru e dobrem os carrinhos nas escadas.',
                      obs='Desçam pelas lojas de cerâmica e doces. No domingo de feriado, deixem tempo para atravessar as ruas cheias.')
        r.trecho('p4', 'jt', [
            r.estacao('ke', 'Keage', 35.008, 135.7905),
            r.estacao('hi', 'Higashiyama', 35.0092, 135.78),
            r.estacao('km', 'Kiyomizu-michi', 34.998015, 135.777141), kz, sn], [
                r.pe('p4', 'ke', 0.7, 12), r.trem('ke', 'hi', 1, 2, 220, 'Metrô Tozai'),
                _onibus(r, 'hi', 'km', 1.6, 12, 230, 'Ônibus 202 ou 206', 'Usem o ponto Higashiyama Sanjo, no sentido Gion.'),
                r.pe('km', 'kz', 0.7, 15), r.pe('kz', 'sn', 0.6, 10),
                r.pe('sn', 'jt', 1.7, 32, 'Sigam pela Nene-no-michi e atravessem o rio na ponte Shijo-Ohashi.')])
        tarde = 'Nanzen-ji, Kiyomizu-dera e descida pelas ladeiras de Higashiyama'
    elif 'eikando' in ativas:
        templo = r.visita('ei', 2, 'Eikan-dō', '13:50', '14:35', 'templo', area='Higashiyama',
                          ingresso=1000, horario='entrada das 9h às 16h', bebe='CANGURU',
                          obs='Contornem o lago e procurem a estátua do Amida que olha para trás. O carrinho circula na parte baixa do jardim.')
        r.trecho('p3', 'p4', [templo], [r.pe('p3', 'ei', 0.5, 10, 'Sigam ao sul pelo canal.'), r.pe('ei', 'p4', 0.6, 10)])
        r.hora('p4', '14:45', '15:25')
        r.trecho('p4', 'ch', [], [r.pe('p4', 'ch', 1.4, 25, 'Sigam pelo lado sul de Okazaki até a Jingu-michi.')])
        tarde = 'Eikan-dō, Nanzen-ji, portão do Chion-in e compras nas galerias'
    elif 'compras' in ativas:
        r.trecho('p4', 'tm', [
            r.estacao('ke', 'Keage', 35.008, 135.7905),
            r.estacao('sh', 'Kyoto Shiyakusho-mae', 35.011, 135.7683)], [
                r.pe('p4', 'ke', 0.7, 12), r.trem('ke', 'sh', 2.2, 5, 220, 'Metrô Tozai'),
                r.pe('sh', 'tm', 0.7, 12, 'Sigam pela Teramachi em direção à Shijo.')])
        r.hora('tm', '15:20', '17:45')
        tarde = 'Nanzen-ji e metrô para as compras em Teramachi e Shinkyogoku'
    r.g['resumo'] = f'{manha}. Depois do Ginkaku-ji e do Caminho dos Filósofos, {tarde}. Jantar em Kawaramachi às 18h.'


def _kawaguchiko(ativas, r):
    passeio = 'ônibus até o Oishi Park'
    if ativas & {'kubota', 'hotel'}:
        ida = _onibus(r, 'e3', 'e4', 5.5, 22, 440, 'Ônibus turístico, linha vermelha', 'Desçam no ponto do Museu Itchiku Kubota.')
        r.trecho('e3', 'e4', [], [ida])
        r.hora('e4', '13:22')
        if 'kubota' in ativas:
            museu = r.visita('kubota', 0, 'Museu Itchiku Kubota', '13:30', '14:40', 'museu',
                             area='Kawaguchiko', ingresso=1500, horario='10h às 16h30, entrada até as 16h',
                             obs='Vejam como o artista usou os quimonos para formar paisagens contínuas. Saiam às 14h40 para o check-in no La Vista.')
            r.trecho('e4', 'p4', [museu], [r.pe('e4', 'kubota', 0.2, 5), r.pe('kubota', 'p4', 0.5, 10)])
            passeio = 'visita ao Museu Itchiku Kubota'
        else:
            r.hora('p4', '13:30', '15:25')
            r.a('p4')['nome'] = 'La Vista Fujikawaguchiko'
            r.a('p4')['obs'] = 'Mesmo que o ônibus de Mishima atrase, há margem até o check-in das 15h. Se chegarem cedo, vocês podem pedir à recepção para guardar as mochilas. A equipe confirma o horário do jantar por ordem de chegada.'
            passeio = 'linha vermelha até o ponto do Museu Kubota e caminhada curta até o hotel'
    if 'barco' in ativas:
        pier = r.estacao('pier', 'Píer Funatsu, barco Ensoleillé', 35.5036, 138.7698)
        pier['hora'] = '13:15'
        r.trecho('al', 'p3', [pier], [
            r.pe('al', 'pier', 0.8, 13, 'Vão até a bilheteria do barco para o Oishi Park.'),
            dict(r.trem('pier', 'p3', 3.5, 15, 1000, 'Barco Ensoleillé', 'Embarquem às 13h15. Confiram a operação e a lotação antes de pagar.'), modo='barco')])
        r.a('p3')['obs'] = 'A travessia termina no Oishi Park. Percorram a margem do lago e voltem de ônibus, na linha vermelha, até o ponto do Museu Itchiku Kubota.'
        passeio = 'barco das 13h15 até o Oishi Park'
    fim = 'banho termal antes do jantar'
    if 'asama' in ativas:
        santuario = r.visita('asama', 2, 'Kawaguchi Asama e os sete cedros', '15:55', '16:35', 'templo',
                             area='Kawaguchiko', terreno='O piso do santuário é de cascalho.',
                             obs='Visitem os sete cedros na parte baixa do santuário. Voltem pelo mesmo caminho às 16h35. Reservem os banhos do hotel para depois do jantar.')
        r.trecho('p4', 'jt', [santuario], [r.pe('p4', 'asama', 1.5, 30), r.pe('asama', 'jt', 1.5, 30)])
        r.g['titulo'] = 'De Kyoto ao Fuji e aos cedros de Kawaguchi Asama'
        fim = 'caminhada ao Kawaguchi Asama antes do jantar'
    r.g['resumo'] = f'Hikari até Mishima e ônibus para Kawaguchiko. Depois do almoço, {passeio}. Check-in no La Vista e {fim} das 17h30.'


def _partida(ativas, r):
    if 'gotemba' in ativas:
        _gotemba(r)
        return
    if 'asama' in ativas:
        santuario = r.visita('asama', 1, 'Santuário Kawaguchi Asama', '11:05', '11:45', 'templo',
                             area='Kawaguchiko', terreno='O pátio tem cascalho. Fiquem na parte baixa, junto aos cedros.',
                             obs='Vejam os sete cedros e voltem até o ponto do Music Forest. Se o ônibus da ida estiver cheio, fiquem à beira do lago e preservem o embarque das 14h30.')
        r.trecho('p1', 'e5', [
            r.estacao('tele', 'Pleasure Cruiser / Ropeway Entrance', 35.5036, 138.7698),
            r.estacao('mf', 'Kawaguchiko Music Forest Museum', 35.52193, 138.76971), santuario,
            r.estacao('mf2', 'Kawaguchiko Music Forest Museum', 35.52193, 138.76971)], [
                r.pe('p1', 'tele', 0.3, 6),
                _onibus(r, 'tele', 'mf', 2.7, 10, 230, 'Linha vermelha', 'Desçam no ponto do Music Forest. Confiram o horário de volta.'),
                r.pe('mf', 'asama', 1.4, 25), r.pe('asama', 'mf2', 1.4, 25),
                _onibus(r, 'mf2', 'e5', 4.8, 22, 370, 'Linha vermelha', 'Usem o primeiro ônibus de volta à estação.')])
        manha = 'Teleférico e caminhada até o santuário Kawaguchi Asama'
    elif 'patrimonio' in ativas:
        centro = r.visita('centro', 4, 'Centro do Patrimônio Mundial do Fuji', '09:15', '11:40', 'museu',
                          area='Funatsu', horario='9h às 17h', bebe='CARRINHO OK',
                          obs='Comecem pela exposição coberta. Na chegada, confiram o ônibus de volta para a estação. Reservem tempo para almoçar e retirar as mochilas.')
        r.trecho('e1', 'e5', [centro], [
            _onibus(r, 'e1', 'centro', 1.8, 10, 180, 'Ônibus local', 'Desçam em Fujisan World Heritage Center.'),
            _onibus(r, 'centro', 'e5', 1.8, 10, 180, 'Ônibus local', 'Voltem para Kawaguchiko Station.')])
        manha = 'Exposição sobre o Fuji no Centro do Patrimônio Mundial'
    else:
        barco = 'appare' in ativas
        nome = 'Barco Appare no lago Kawaguchi' if barco else 'Lago Kawaguchi e píer Funatsu'
        texto = ('O passeio de barco leva 20 minutos. O tempo previsto inclui a espera pelo embarque. A bilheteria informa a próxima saída e como embarcar com os carrinhos.'
                 if barco else 'Perto do píer Funatsu, vocês podem caminhar à beira do lago e fotografar os barcos. Se os bebês precisarem de um lanche, dá tempo antes da volta a pé à estação.')
        lago = r.visita('lago', None, nome, '10:20', '11:40', 'passeio' if barco else 'parque',
                        ponto=dict(lat=35.5036, lng=138.7698, gmaps='Kawaguchiko Sightseeing Boat Appare'),
                        foto='lago-kawaguchi', area='Funatsu', ingresso=1000 if barco else 0, obs=texto)
        lago['fotonota'] = 'Margem do lago Kawaguchi'
        r.trecho('p1', 'e5', [lago], [
            r.pe('p1', 'lago', 0.3, 6, 'Desçam até a margem do lago.'), r.pe('lago', 'e5', 0.9, 16)])
        manha = 'Teleférico e ' + ('barco Appare' if barco else 'margem do lago Kawaguchi, perto do píer Funatsu')
    hora = '12:55' if 'asama' in ativas else '12:15'
    r.hora('e5', hora, '14:05')
    r.p('e5')['nome'] = 'Almoço e retirada das mochilas em Kawaguchiko'
    r.p('e5')['texto'] = 'Almocem perto da estação e retirem as mochilas até as 14h05. Confiram o ponto do ônibus para Shinjuku na praça em frente.'
    almoco = '12h55' if 'asama' in ativas else '12h15'
    r.g['resumo'] = f'{manha}. Almoço às {almoco} na estação de Kawaguchiko. O ônibus das 14h30 segue para Shinjuku e o metrô leva o grupo a Ojima.'


def _gotemba(r):
    r.trecho('p1', 'e5', [], [r.pe('p1', 'e5', 0.9, 16, 'Voltem à estação pela margem do lago.')])
    r.hora('e5', '10:45', '11:50')
    r.p('e5')['texto'] = 'Retirem as mochilas na estação e almocem às 11h. Apresentem-se no ponto 6 antes da partida para Gotemba.'
    r.hora('p3', '12:10', '13:20')
    r.p('p3').update(sai='out', alerta='Confirmem lugares para os 13 nos dois ônibus antes de trocar a passagem direta para Shinjuku.')
    r.a('p3').update(nome='Ônibus de Kawaguchiko ao outlet de Gotemba', horario='12h10 às 13h20',
                    obs='No ponto 6, peguem o ônibus da Fujikyu para o Gotemba Premium Outlets. A tarifa de referência é de ¥2.300 por adulto. Confiram o desconto na compra pela internet.')
    r.p('p3')['links'] = [['Horários e reservas da Fujikyu', 'https://bus.fujikyu.co.jp/highway/gotemba/']]
    r.d['compras'].pop('p3', None)
    outlet = r.visita('out', 5, 'Compras no Gotemba Premium Outlets', '13:20', '15:30', 'compras',
                      area='Gotemba', horario='10h às 20h em março', bebe='CARRINHO OK',
                      obs='Na chegada, localizem o ponto de volta e escolham as lojas no mapa do outlet. Encerrem as compras às 15h30 para embarcar com as mochilas e os carrinhos.')
    bus = r.visita('odakyu', None, 'Ônibus de Gotemba a Shinjuku', '15:50', '17:30', 'evento',
                   ponto=outlet, foto='alt5', ingresso=None, area='Gotemba', horario='15h50 às 17h30',
                   obs='Reservem o ônibus da Odakyu para o terminal Busta Shinjuku. A passagem custa ¥2.000 por adulto. Se o trânsito atrasar a chegada, avisem a hospedagem e a Yamato.')
    bus['links'] = [['Horários e reservas para Shinjuku', 'https://www.premiumoutlets.co.jp/gotemba/access/bus/detail7024.html']]
    bus.update(sai='e6', fotonota='Gotemba Premium Outlets, local de embarque')
    r.trecho('p3', 'e6', [outlet, bus], [
        _onibus(r, 'p3', 'out', 36, 70, 2300, 'Fujikyu', 'Desçam no Gotemba Premium Outlets.'),
        r.pe('out', 'odakyu', 0.4, 8, 'Voltem ao terminal de ônibus do outlet.'),
        _onibus(r, 'odakyu', 'e6', 100, 100, 2000, 'Odakyu Highway Bus', 'Desembarquem no terminal Busta Shinjuku.')])
    r.hora('e6', '17:30')
    r.hora('p4', '17:50', '18:18')
    r.a('p4')['obs'] = 'A linha Toei Shinjuku segue direto até Ojima em 14 estações. A tarifa é de ¥280. Reservem tempo para os elevadores no horário de pico.'
    r.hora('e7', '18:18')
    r.hora('ck', '18:25', '19:00')
    r.hora('jt', '19:10', '20:20')
    r.p('jt').update(nome='Jantar em Ojima e entrega das malas',
                     texto='Combinem com a hospedagem o recebimento das malas da Yamato entre 19h e 21h. Se a recepção puder receber tudo, jantem no Saizeriya. Caso precisem aguardar a entrega, comprem o jantar no Aeon e voltem à hospedagem. Levem também o café da manhã e a água para a DisneySea.')
    r.hora('fim', '20:30')
    r.g['titulo'] = 'Teleférico, outlet de Gotemba e chegada a Ojima'
    r.g['resumo'] = 'Depois do teleférico, almocem na estação e peguem o ônibus das 12h10 até o outlet. Às 15h50, sigam para Shinjuku. Confirmem o check-in em Ojima por volta das 18h25 e a entrega das malas à noite.'
