"""O grupo sai junto de Tengachaya, inclusive quando adianta o café para visitar o Kizu."""


def opcoes(n, universal):
    if n == 2:
        return [
            dict(id='kizu', nome='Incluir o Mercado Kizu', alt=0, grupo='manha',
                 texto='Tomem café às 7h15 e saiam às 8h05. Visitem as peixarias do Kizu antes de seguir para Namba Yasaka. O almoço continua no Kuromon.'),
            dict(id='direto', nome='Ir direto ao Kuromon', alt=1, grupo='manha',
                 texto='Para pular o Kizu e o santuário, tomem café às 8h30 e saiam às 9h15. Peguem a linha Sakaisuji até Nippombashi.'),
            dict(id='nakazakicho', nome='Trocar a LUCUA SOUTH por Nakazakicho', alt=2,
                 texto='Troquem a visita às lojas da Nintendo e de Star Wars por uma volta entre os cafés e brechós do bairro. Dali, sigam a pé até o Umeda Sky.'),
            dict(id='tarde', nome='Almoçar às 11h30 e entrar no aquário às 13h30', alt=3,
                 texto='Assim dá para passear mais uma hora no Kuromon. Confiram se há ingressos para o Kaiyukan nesse horário.'),
            dict(id='sem-mirante', nome='Pular o mirante se o céu fechar', alt=4,
                 texto='Fiquem mais tempo nas lojas ou nos cafés e sigam direto para o jantar no subsolo do Umeda Sky.'),
        ]
    return [
        dict(id='hankai', nome='Ir de bonde até Tennoji',
             texto='O bonde Hankai para em frente ao Sumiyoshi Taisha. Dobrem os carrinhos antes de embarcar. A plataforma é estreita e há um degrau na entrada. Contem com ¥240 por pessoa.'),
        dict(id='kaminari', nome='Incluir o sumô no Kaminari Ichimon', grupo='sumo', alt=0,
             texto='Em vez de passear por Shinsekai à tarde, assistam à demonstração das 16h em Imamiya. Confirmem se há lugar para os 13 e se os bebês podem entrar.'),
        dict(id='edion', nome='Assistir ao torneio na EDION Arena Osaka', grupo='sumo', alt=1,
             texto='Depois do almoço, sigam direto para a arena. As lutas vão até as 18h. Nesse dia, pulem o Shitennoji e o Tenshiba e cheguem a Shinsekai para jantar às 18h45.'),
    ]


def aplicar(n, ativas, r, universal):
    if n == 2:
        aquario(ativas, r)
    else:
        tennoji(ativas, r)


def aquario(ids, r):
    base = r.p('base')
    for campo in ('cafe', 'fimCafe'):
        base[campo] = base[campo].replace('h', ':').zfill(5)
    tarde = 'tarde' in ids
    bairro = 'nakazakicho' in ids
    subir = 'sem-mirante' not in ids
    manha = 'Vejam a cabeça de leão no santuário Namba Yasaka'
    if 'kizu' in ids:
        base.update(hora='08:05', cafe='07:15', fimCafe='07:45')
        kizu = r.visita('kz', 0, 'Mercado Kizu', '08:30', '08:55', tipo='comida', area='Daikokucho',
                        obs='Percorram as peixarias e as bancas de atacado. A maioria fecha por volta das 11h. Saiam às 8h55 para o santuário.',
                        terreno='O piso perto das bancas costuma ficar molhado. Deixem a passagem livre para os carregadores.', bebe='CARRINHO C/ ESFORÇO')
        r.trecho('nk', 'p2', [r.estacao('ie','Imamiyaebisu (Nankai)',34.65495,135.50156), kizu],
            [r.trem('nk','ie',2.1,5,180,'Nankai Koya','Escolham o trem local para Namba, que para em Imamiyaebisu.'),
             r.pe('ie','kz',0.45,8,'Sigam pela saída oeste até o mercado.'),
             r.pe('kz','p2',0.92,18,'Sigam a pé para o santuário de Namba Yasaka.')])
        manha = 'Visitem o Mercado Kizu e o santuário Namba Yasaka'
    if 'direto' in ids:
        base.update(hora='09:15', cafe='08:30', fimCafe='09:00')
        r.trecho('base','p1',[r.estacao('sk','Tengachaya (Sakaisuji)',34.63768,135.49713),
                             r.estacao('np','Nippombashi (Sakaisuji)',34.66679,135.50739)],
            [r.pe('base','sk',0.2,4),r.trem('sk','np',3.5,9,240,'Sakaisuji','Sigam no sentido de Tenjimbashisuji Rokuchome.'),
             r.pe('np','p1',0.4,7,'Entrem pela ponta norte da galeria do Kuromon.')])
        manha = 'Peguem o metrô direto até Nippombashi'

    if tarde:
        r.hora('p1','09:55','12:20')
        r.a('p1')['obs'] = ('Percorram as bancas com calma e aproveitem a manhã para provar as frutas. '
            'Peçam uma mesa para 13 no Kuromon Sanpei às 11h30. Se preferirem comprar porções nas bancas, usem as mesas gratuitas do Information Center.')
        r.p('p1')['alerta'] = 'Saiam pela ponta norte do Kuromon até as 12h20.'
        next(l for l in r.g['pernas'] if l['de']=='p1')['desc'] = 'Sigam para a estação Nippombashi pela saída norte da galeria.'
        entrada = next(l for l in r.g['pernas'] if l['para']=='kk')
        entrada.update(min=17, desc='Sigam pela saída 1. Contem com mais cinco minutos para os elevadores e a fila de entrada com os carrinhos.')
        r.hora('kk','13:30','16:00')
        r.a('kk')['horario'] = 'entrada prevista às 13h30'
        r.p('kk')['alerta'] = r.p('kk')['alerta'].replace('12h15','13h30')
        r.d['compras']['kk'][0]['hora'] = '13:30'
        r.hora('lc','16:50','18:20')
        r.hora('p6','18:40','19:45')
        r.a('p6')['obs'] = 'Confiram a visibilidade antes de subir. Do terraço circular entre as torres, dá para ver as luzes da cidade e o rio Yodo.'
        r.p('p6')['must'] = ['Vista noturna do rio Yodo e dos prédios de Umeda']
        r.hora('tk','19:50','21:05')
        r.hora('fim','22:00')

    inicio, fim = ('16:50','18:20') if tarde else ('15:35','17:05')
    if not subir:
        fim = '18:20' if tarde or bairro else '18:05'
        r.hora('tk','18:45','20:00')
        r.hora('fim','20:55')
        r.trecho('lc','tk',[],[r.pe('lc','tk',1.15,20,'Passem pelo parque Umekita e desçam ao subsolo do Umeda Sky.')])
        r.hora('lc',inicio,fim)
    if bairro:
        destino = 'p6' if subir else 'tk'
        nak = r.visita('naka',2,'Cafés e brechós de Nakazakicho','17:05' if tarde else '15:50',
                       '18:05' if tarde or not subir else '16:50', area='Nakazakicho',
                       obs='Entre as casas de madeira, procurem os brechós e as lojas de cerâmica. Para descansar, escolham um café com espaço para os 13.',
                       terreno='Algumas lojas têm degraus e pouco espaço para os carrinhos.')
        r.trecho('e7',destino,[nak],[r.pe('e7','naka',1.15,23,'Sigam para o leste e passem ao lado da estação Hankyu.'),
                                    r.pe('naka',destino,1.85,35,'Voltem pelo Grand Front e sigam pelo parque Umekita.')])
        base['alerta'] = 'Levem água e um lanche para a saída do aquário.'
    else:
        r.p('lc')['alerta'] = r.p('lc')['alerta'].split('Encontro')[0].strip() + ' Desçam ao térreo para sair às ' + fim.replace(':','h') + '.'
    local = 'Nakazakicho' if bairro else 'LUCUA SOUTH'
    refeicao = '11h30' if tarde else '10h30'
    sessao = '13h30' if tarde else '12h15'
    final = ('e subam ao mirante do Umeda Sky ' + ('à noite' if tarde else 'para ver o pôr do sol')) if subir else 'e jantem no Takimi-koji'
    r.g.update(titulo='Kuromon, aquário Kaiyukan, ' + local + (' e Umeda Sky' if subir else ' e jantar em Umeda'),
               resumo='Tomem café no apartamento em Tengachaya às ' + base['cafe'].lstrip('0').replace(':','h') +
               '. ' + manha + ' e almocem no Kuromon às ' + refeicao + '. Reservem a entrada no aquário para as ' +
               sessao + '. Depois, visitem ' + ('os cafés de ' if bairro else 'as lojas da ') + local + ' ' + final + '.')


def tennoji(ids, r):
    r.p('su')['alerta'] = r.p('su')['alerta'].split(' Quem')[0]
    r.p('tb')['alerta'] = 'Há banheiro e trocador perto dos restaurantes.'
    r.a('tb')['obs'] = 'Descansem no gramado ou usem as mesas do parque para alimentar os bebês. Se chover, façam a pausa no Tennoji MIO.'
    r.a('p3')['terreno'] = 'As ruas são planas. Na Yokozuna, peçam uma mesa para 13 com espaço para os carrinhos.'
    if 'hankai' in ids:
        # A estação JR Tennoji também é usada após o parque.
        jr = r.p('jt')
        bonde = [r.estacao('ht','Sumiyoshitorii-mae',34.613,135.4907),
                 r.estacao('he','Tennoji-ekimae',34.6465,135.5128)]
        r.trecho('su','al',bonde+[jr],[r.pe('su','ht',0.31,7),r.trem('ht','he',4.4,18,240,'Hankai',
                  'Esperem o bonde para Tennoji-ekimae. Dobrem os carrinhos antes de subir.'),
                  r.pe('he','jt',0.23,6),r.pe('jt','al',0.14,4)])
    else:
        next(l for l in r.g['pernas'] if l['de']=='su')['desc'] = 'Voltem à estação Sumiyoshitaisha para pegar a Nankai.'
    compras = r.d['compras'].pop('sm')
    if 'edion' in ids:
        r.hora('al','11:30','13:25')
        arena = r.visita('ed',1,'Torneio de sumô na EDION Arena Osaka','14:30','18:00',tipo='espetaculo',area='Namba',
                  obs='No quarto dia do torneio de março, assistam às lutas das divisões profissionais. A venda começa em 06/02 no Japão. O preço varia conforme o setor. Antes de comprar, confirmem as regras para os três bebês.',
                  terreno='Perguntem onde deixar os carrinhos.',ingresso=None)
        r.trecho('al','p3',[r.estacao('te','Tennoji (Midosuji)',34.647,135.514),
            r.estacao('na','Namba (Midosuji)',34.665,135.5004),arena,r.estacao('nv','Namba (Midosuji)',34.6648,135.5)],
            [r.pe('al','te',0.3,8),r.trem('te','na',3.6,9,240,'Midosuji'),
             r.pe('na','ed',0.64,24,'Esses 24 minutos incluem a fila da entrada. Deixem os ingressos à mão.'),
             r.pe('ed','nv',0.64,14),r.trem('nv','dm',2.2,7,190,'Midosuji'),r.pe('dm','p3',0.6,12)])
        r.hora('p3','18:45','20:15')
        r.hora('fim','20:40')
        r.d['compras']['ed'] = [x for x in compras if x['id']=='sumo-torneio']
        r.a('p3')['obs']='Jantem na Yokozuna, perto da torre Tsūtenkaku. Peçam os espetos de kushikatsu aos poucos para provar vários recheios.'
        r.g.update(titulo='Sumiyoshi Taisha, torneio de sumô e Shinsekai',
                   resumo='Visitem o santuário, almocem no Tennoji MIO e sigam para a EDION Arena em Namba. Depois das lutas, jantem em Shinsekai às 18h45.')
        return
    if 'kaminari' in ids:
        r.d['compras']['sm'] = [x for x in compras if x['id']=='sumo']
        r.p('sm')['alerta'] = 'Antes de reservar, confirmem o tipo de ingresso, a idade mínima e o espaço para os carrinhos.'
        next(l for l in r.g['pernas'] if l['de']=='tb')['desc']='Voltem à estação JR Tennoji para seguir até Imamiya.'
        r.g.update(titulo='Sumiyoshi, Shitennoji, sumô no Kaminari e Shinsekai',
                   resumo='Visitem o Sumiyoshi Taisha de manhã e o Shitennoji depois do almoço. Após a pausa no Tenshiba, peguem o trem da JR para a apresentação das 16h em Imamiya. Às 18h, jantem em Shinsekai.')
    else:
        r.hora('tb','14:25','15:35')
        passeio = r.visita('jan',None,'Janjan Yokocho e ruas de Shinsekai','15:55','17:45',area='Shinsekai',
                        ponto=dict(lat=34.6499,lng=135.5059,gmaps='Janjan Yokocho, Osaka'),foto='tsutenkaku-dia',
                        obs='Entrem na galeria Janjan Yokocho, perto do zoológico. Parem para um lanche e passem pelos fliperamas a caminho da torre Tsūtenkaku.',
                        terreno='A galeria é estreita. Caminhem em fila nos trechos de maior movimento.')
        r.trecho('tb','p3',[passeio],[r.pe('tb','jan',0.9,20,'Atravessem o parque em direção a Shinsekai.'),
                                      r.pe('jan','p3',0.45,10)])
        r.g.update(titulo='Sumiyoshi Taisha, Shitennoji e Shinsekai',
                   resumo='Comecem no santuário Sumiyoshi Taisha. Depois do almoço no Tennoji MIO, visitem o Shitennoji e façam uma pausa no Tenshiba. À tarde, explorem Shinsekai a pé até o jantar às 18h.')
