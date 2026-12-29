"""O grupo sai junto de Tengachaya, inclusive quando adianta o café para visitar o Kizu."""


def opcoes(n, universal):
    if n == 2:
        return [
            dict(id='kizu', nome='Incluir o Mercado Kizu', alt=0,
                 texto='Tomem café às 7h15 e saiam às 8h05. Visitem as peixarias do Kizu antes de seguir para Namba Yasaka. O almoço continua no Kuromon.'),
            dict(id='nakazakicho', nome='Trocar a LUCUA SOUTH por Nakazakicho', alt=1,
                 texto='Troquem a visita às lojas da Nintendo e de Star Wars por uma volta entre os cafés e brechós do bairro. Dali, sigam a pé até o Umeda Sky.'),
            dict(id='tarde', nome='Almoçar às 11h30 e entrar no aquário às 13h30', alt=2,
                 texto='Assim dá para passear mais uma hora no Kuromon. Confiram se há ingressos para o Kaiyukan nesse horário.'),
            dict(id='sem-mirante', nome='Pular o mirante se o céu fechar', alt=3,
                 texto='Fiquem mais tempo nas lojas ou nos cafés e sigam direto para o jantar no subsolo do Umeda Sky.'),
        ]
    return [
        dict(id='hankai', nome='Ir de bonde até Tennoji',
             texto='O bonde Hankai para em frente ao Sumiyoshi Taisha. Dobrem os carrinhos antes de embarcar. A plataforma é estreita e há um degrau na entrada. Contem com ¥240 por pessoa.'),
        dict(id='kaminari', nome='Trocar o show de Shinsekai pelo Kaminari Ichimon', alt=0,
             texto='Saiam do Tenshiba às 15h05. A sessão das 16h em Imamiya inclui lutas de ex-profissionais. A GetYourGuide oferece quatro lugares na primeira fila com luta garantida. Para uma quinta luta, consultem a casa. Jantem às 18h e passem pela Janjan Yokocho a caminho do metrô.'),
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
        nak = r.visita('naka',1,'Cafés e brechós de Nakazakicho','17:05' if tarde else '15:50',
                       '18:05' if tarde or not subir else '16:50', area='Nakazakicho',
                       obs='Entre as casas de madeira, procurem os brechós e as lojas de cerâmica. Se quiserem provar os doces de um dos cafés, perguntem se há lugar para os 13.',
                       terreno='Algumas lojas têm degraus e pouco espaço para os carrinhos.')
        r.trecho('e7',destino,[nak],[r.pe('e7','naka',1.15,23,'Sigam para o leste e passem ao lado da estação Hankyu.'),
                                    r.pe('naka',destino,1.85,35,'Voltem pelo Grand Front e sigam pelo parque Umekita.')])
        base['alerta'] = 'Levem água e um lanche para a saída do aquário.'
    else:
        r.p('lc')['alerta'] += ' Desçam ao térreo para sair às ' + fim.replace(':','h') + '.'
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
    r.a('p3')['terreno'] = 'As ruas são planas. Na Yokozuna, peçam uma mesa para 13 com espaço para os carrinhos.'
    if 'hankai' in ids:
        # O desembarque do bonde fica ao lado da estação JR Tennoji.
        jr = r.p('jt')
        bonde = [r.estacao('ht','Sumiyoshitorii-mae',34.613,135.4907),
                 r.estacao('he','Tennoji-ekimae',34.6465,135.5128)]
        r.trecho('su','al',bonde+[jr],[r.pe('su','ht',0.31,7),r.trem('ht','he',4.4,18,240,'Hankai',
                  'Esperem o bonde para Tennoji-ekimae. Dobrem os carrinhos antes de subir.'),
                  r.pe('he','jt',0.23,6),r.pe('jt','al',0.14,4)])
    else:
        next(l for l in r.g['pernas'] if l['de']=='su')['desc'] = 'Voltem à estação Sumiyoshitaisha para pegar a Nankai.'
    if 'kaminari' not in ids:
        return
    r.hora('tb','14:25','15:05')
    r.hora('p3','18:00','19:45')
    r.hora('fim','20:10')
    sm = r.p('sm')
    local = r.g['alternativas'][0]
    r.f['sm'] = r.f['alt0']
    convite = r.d['compras']['sm'][0]
    convite.update(convite.pop('alternativa'))
    convite['quando'] = convite.pop('abreTexto')
    a = r.a('sm')
    a.update(nome=convite['nome'], area='Imamiya', periodo='Tarde', duracao='1h50 com a entrada',
             horario='Cheguem às 15h40 para a sessão das 16h às 17h30.', ingresso=convite['adulto'],
             obs='Ex-lutadores mostram as técnicas do sumô. Para enfrentar um deles, vocês vestem o mawashi, a faixa de sumô, sobre camiseta e shorts. A oferta de primeira fila da GetYourGuide garante o desafio para até quatro pessoas. A quinta luta depende de confirmação da casa.',
             terreno='A bilheteria cobra ¥500 por bebê de até 2 anos. Perguntem onde guardar os três carrinhos.', bebe='—')
    sm.update({k: local['ponto'][k] for k in ('lat','lng','gmaps')}, ativ=a['nome'], destino='o Kaminari Ichimon',
              foco=local['foco'], fotonota=local['fotonota'], hora='15:40', fim='17:30',
              links=local['links'] + [['Ingressos das 16h',convite['link']]],
              alerta='O valor de ¥13.000 por adulto é o da bilheteria. Antes de comprar, confirmem quantas lutas o ingresso escolhido inclui.',
              must=['Rituais e demonstração dos golpes','Desafio com um ex-lutador para os participantes confirmados','Foto com os lutadores'])
    r.trecho('tb','p3',[
        r.estacao('jv','Tennoji (JR)',34.6476,135.51375),
        r.estacao('j1','Imamiya (JR)',34.654,135.493), sm,
        r.estacao('ji','Imamiya (JR)',34.654,135.493),
        r.estacao('js','Shin-Imamiya (JR)',34.6499,135.503)],[
        r.pe('tb','jv',0.5,10,'Voltem à estação JR Tennoji para seguir até Imamiya.'),
        r.trem('jv','j1',2.2,4,150,'JR Loop','Peguem o trem local sentido Shin-Imamiya. Imamiya é a segunda parada.'),
        r.pe('j1','sm',0.3,6,'Passem sob os trilhos e sigam para o sul.'),
        r.pe('sm','ji',0.3,6),r.trem('ji','js',1.2,2,150,'JR Loop','Desçam na primeira estação, sentido Tennoji.'),
        r.pe('js','p3',0.7,12,'Usem a saída leste e sigam em direção à torre Tsūtenkaku.')])
    r.g.update(titulo='Sumiyoshi Taisha, Shitennoji e sumô no Kaminari Ichimon',
               resumo='Visitem o Sumiyoshi Taisha de manhã e o Shitennoji depois do almoço. Do Tenshiba, voltem à estação Tennoji para pegar o trem até Imamiya. O sumô começa às 16h. Jantem em Shinsekai às 18h e passem pela Janjan Yokocho na volta para o metrô.')
