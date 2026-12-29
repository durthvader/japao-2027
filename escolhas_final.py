"""Escolhas para a chegada ao Japão e os últimos dias em Osaka."""


def opcoes(n, universal):
    if n == 1:
        return [dict(id='rapit', nome='Ir de Rapi:t até Tengachaya', alt=0,
                     texto='O Rapi:t tem assento marcado e custa ¥700 a mais por adulto. Comprem os bilhetes depois de pegar as malas.')]
    if n == 16 and universal:
        return [
            dict(id='sem-castelo', nome='Ir direto a Shinsaibashi', alt=2,
                 texto='Se o trem atrasar ou chover, pulem o castelo e façam o check-in a partir das 15h. O jantar continua às 18h45.'),
            dict(id='cruzeiro', nome='Cruzeiro Tombori às 18h', alt=3,
                 texto='Reservem os 13 lugares. Depois do castelo, vocês terão 25 minutos para fazer compras, das 17h às 17h25.'),
        ]
    if n == 16:
        return [
            dict(id='cruzeiro', nome='Cruzeiro Tombori às 17h30', alt=4, grupo='canal',
                 texto='O passeio de barco dura 20 minutos e substitui a visita à Amerikamura. Confirmem a reserva para 13 antes de sair.'),
            dict(id='canal', nome='Dotonbori de dia, a pé', grupo='canal',
                 texto='Pulem a Amerikamura e caminhem junto ao canal antes do jantar das 18h.'),
            dict(id='chuva', nome='Ficar nas galerias em caso de chuva', alt=3, grupo='canal',
                 texto='Em vez de passar pela Amerikamura, tomem um café na galeria coberta e jantem perto da ponte Ebisubashi.'),
        ]
    if n == 17 and universal:
        return [dict(id='nintendo-tarde', nome='Nintendo no fim da tarde', alt=0,
                     texto='Se o aplicativo confirmar o acesso à Nintendo por volta das 15h30, visitem a área de Harry Potter pela manhã.')]
    if n == 17:
        return [
            dict(id='gozabune', nome='Barco pelo fosso do castelo', alt=2, grupo='castelo',
                 texto='O Gozabune das 10h substitui a visita ao jardim. Antes de comprar os bilhetes, confiram se há lugar para os 13 no mesmo barco.'),
            dict(id='chuva', nome='Museu da torre e galerias cobertas', alt=3, grupo='castelo',
                 conflitos=['dotonbori', 'umeda', 'museu', 'shinsaibashi'],
                 texto='Com chuva, pulem o jardim e Den Den Town. Há escadas na torre e os carrinhos ficam na entrada.'),
            dict(id='dotonbori', nome='Almoçar em Dotonbori', alt=7, conflitos=['museu', 'umeda', 'chuva'],
                 texto='Saiam do castelo e almocem perto da ponte Ebisubashi das 12h35 às 13h35. Depois, sigam a pé para as lojas.'),
            dict(id='shinsaibashi', nome='Mais compras em Shinsaibashi', alt=1, grupo='tarde', conflitos=['chuva'],
                 texto='Se ainda faltarem roupas ou produtos de farmácia, troquem Den Den Town pela galeria de Shinsaibashi.'),
            dict(id='umeda', nome='Visitar o Umeda Sky à tarde', alt=5, grupo='tarde', conflitos=['dotonbori', 'chuva'],
                 texto='Se o tempo impediu a subida ao mirante em 16/03, troquem Den Den Town pelo Umeda Sky. O jantar continua às 18h.'),
            dict(id='museu', nome='Antecipar o Museu da Moradia', alt=6, grupo='tarde', conflitos=['dotonbori', 'chuva'],
                 texto='Almocem na Tenjinbashi-suji e visitem o museu no lugar de Den Den Town. Em 01/04, sigam direto para o aeroporto.'),
        ]
    if n == 18:
        return [
            dict(id='aeroporto', nome='Ir direto ao KIX com as malas', alt=0, grupo='manha',
                 texto='Pulem o museu e a galeria. Façam o check-out até as 10h e almocem no aeroporto. O voo sai às 18h55.'),
            dict(id='sem-malas', nome='Seguir da estação para o aeroporto', grupo='manha',
                 texto='Se já enviaram as malas ao KIX, visitem o museu e almocem na galeria. Em Bentencho, troquem de trem sem sair da estação.'),
        ]
    return []


def aplicar(n, ativas, r, universal):
    if n == 1:
        r.a('p1')['terreno'] = 'Usem os elevadores para chegar à plataforma. No trem, mantenham as portas livres ao acomodar as malas e os carrinhos.'
        if 'rapit' in ativas:
            r.g['resumo'] = 'O voo de Doha pousa às 16h25. Depois da imigração, peguem as malas e comprem os bilhetes do Rapi:t até Tengachaya. Deixem a bagagem no apartamento e jantem perto da estação.'
            r.p('e1')['hora'] = '18:36'
            r.p('e2')['hora'] = '19:11'
            r.hora('p1', '19:20', '19:40')
            r.trecho('e1', 'e2', [], [r.trem('e1', 'e2', 39.8, 35, 1670, 'Nankai Rapi:t',
                     'Assentos marcados e espaço para malas. Desçam em Tengachaya.')])
            r.a('p1')['obs'] = ('Em janeiro, o Rapi:t sai às 18h36. Confiram os horários de março no guichê da Nankai. '
                                'O bilhete só vale para o trem escolhido. Se faltarem lugares, procurem a próxima saída com assentos para o grupo.')
    elif n == 16:
        _volta(ativas, r, universal)
    elif n == 17:
        if universal:
            _parque(ativas, r)
        else:
            _castelo(ativas, r)
    elif n == 18:
        _voo(ativas, r, universal)


def _metro(r, de, para, km, minutos, linha, desc, cor='#019A66'):
    return dict(r.trem(de, para, km, minutos, 240, linha, desc), modo='metro', cor=cor)


def _volta(ativas, r, universal):
    if universal:
        if 'sem-castelo' in ativas:
            r.hora('p3', '13:10', '15:15')
            r.p('p3')['alerta'] = 'Deixem as malas a partir do meio-dia. A porta abre por código. Entrem no apartamento às 15h e saiam às 15h15.'
            r.a('p3')['obs'] = 'Aproveitem a espera para descansar perto da estação e cuidar dos bebês. Se o trem atrasar, confirmem o jantar antes das compras.'
            r.trecho('e6', 'e4', [], [_metro(r, 'e6', 'e4', 4.9, 18, 'Chuo + Midosuji', 'Troquem em Hommachi para a Midosuji.')])
            r.p('e6')['hora'] = '15:32'
            r.p('e4').update(nome='Shinsaibashi (Midosuji)', hora='15:50', gmaps='Shinsaibashi Station, Osaka')
            r.hora('p4', '16:00', '18:30')
            r.g['titulo'] = 'De Tóquio a Shinsaibashi e jantar em Dotonbori'
            r.g['resumo'] = 'Almocem no Shinkansen. Depois do check-in em Bentencho, façam compras em Shinsaibashi. O jantar de despedida em Dotonbori começa às 18h45.'
        r.a('p4')['obs'] = 'Confiram o que ainda falta comprar. Na galeria há lojas de roupa e farmácias. A Disney Store fica no 5º andar do Parco. Guardem as notas com os produtos.'
        r.a('p5')['obs'] = 'Reservem mesa para 13 perto da ponte Ebisubashi às 18h45. Depois do jantar, caminhem pela margem iluminada se sobrar tempo. Amanhã o grupo sai cedo para o parque.'
    else:
        r.g['resumo'] = 'Almocem no Shinkansen e deixem as malas em Bentencho. Façam compras em Shinsaibashi das 14h10 às 16h40. Depois, passem pelos brechós da Amerikamura e sigam para Dotonbori. O jantar é às 18h.'
        r.p('am')['alerta'] = 'Saiam às 17h45 para chegar à ponte Ebisubashi às 18h.'
    if 'cruzeiro' in ativas:
        fim, chegada, barco, volta = ('17:25', '17:45', '18h', '18:20') if universal else ('16:40', '17:15', '17h30', '17:50')
        indice = 3 if universal else 4
        r.hora('p4', r.p('p4')['hora'], fim)
        passeio = r.visita('barco', indice, 'Cruzeiro Tombori em Dotonbori', chegada, volta,
                           area='Dotonbori', ingresso=2000, horario='Embarque às ' + barco,
                           obs='Cheguem com os bilhetes ao píer Tazaemonbashi, diante da roda amarela do Don Quijote. O passeio dura 20 minutos. Reservem os 13 lugares por fax com até três meses de antecedência. Consultem a operadora sobre a tarifa de estudante.',
                           bebe='CARRINHO C/ ESFORÇO', terreno='Cada adulto pode levar um bebê no colo de graça. Confirmem onde deixar os carrinhos. O barco não tem banheiro.')
        r.trecho('p4', 'p5', [passeio], [
            r.pe('p4', 'barco', 0.95, 20, 'Sigam pela galeria até o canal e virem à esquerda na margem norte.'),
            r.pe('barco', 'p5', 0.25, 7, 'Voltem pela margem até a ponte Ebisubashi.')])
        r.p('barco')['links'] = r.g['alternativas'][indice]['links']
        r.p('p5').pop('links', None)
        r.g['titulo'] = 'De Tóquio a Osaka e cruzeiro em Dotonbori'
        castelo = 'Visitem o castelo até as 16h05. ' if universal and 'sem-castelo' not in ativas else ''
        r.g['resumo'] = (f'Almocem no Shinkansen e deixem as malas em Bentencho. {castelo}Saiam das lojas às {fim.replace(":", "h")} '
                         f'e cheguem ao píer às {chegada.replace(":", "h")}. O barco sai às {barco} e o jantar começa às ' + ('18h45.' if universal else '18h.'))
    elif 'canal' in ativas or 'chuva' in ativas:
        chuva = 'chuva' in ativas
        trecho = 'uma pausa na galeria coberta' if chuva else 'uma caminhada à beira do canal'
        passeio = r.visita('dia', None, 'Pausa na Shinsaibashi-suji' if chuva else 'Dotonbori à luz do dia',
                           '16:55', '17:45', area='Minami', bebe='CARRINHO OK',
                           obs=('Tomem um café na parte sul da galeria. Aproveitem a pausa para cuidar dos bebês.' if chuva else
                                'Na rua dos restaurantes, procurem o caranguejo mecânico na fachada do Kani Doraku. Voltem pela margem do canal.'),
                           ponto=(dict(lat=34.6706, lng=135.5014, gmaps='Shinsaibashi-suji Shopping Street') if chuva else
                                  dict(lat=34.6688, lng=135.5023, gmaps='Dotonbori, Osaka')),
                           foto='2027-03-31-p3' if chuva else 'dotonbori-dia')
        r.trecho('p4', 'p5', [passeio], [r.pe('p4', 'dia', 0.4 if chuva else 0.75, 9 if chuva else 15),
                                         r.pe('dia', 'p5', 0.25, 6)])
        r.g['resumo'] = f'Almocem no Shinkansen. Depois das compras em Shinsaibashi, façam {trecho}. Jantem às 18h perto da ponte Ebisubashi.'
        r.a('p5')['obs'] = ('Escolham um restaurante na galeria perto da ponte. Se continuar chovendo, sigam pela Ebisubashi-suji até Namba.' if chuva else
                            'Jantem perto da ponte Ebisubashi. Quando os letreiros acenderem, voltem à margem para ver os reflexos na água.')
        if chuva:
            r.p('p5').pop('must', None)
            r.a('p5')['terreno'] = 'As galerias são cobertas. A travessia da ponte fica ao ar livre.'


def _castelo(ativas, r):
    g = r.g
    r.a('p4').update(obs='Na Suruga-ya, procurem os jogos usados, consoles e figuras de coleção que faltaram em Akihabara. Saiam às 15h40 para seguir até o Namba Parks.',
                     terreno='Algumas lojas têm escadas estreitas. Com os carrinhos, prefiram as lojas térreas ou com elevador.')
    r.p('mo').pop('alerta', None)
    r.p('cs')['alerta'] = 'Vejam o castelo por fora e saiam da praça da torre até as 11h30 para almoçar.'
    manha = 'Comecem pelo jardim Nishinomaru e sigam até a praça da torre.'
    if 'gozabune' in ativas:
        b = r.visita('goza', 2, 'Osaka Castle Gozabune', '09:30', '10:20',
                     area='Castelo de Osaka', ingresso=1800, horario='Bilheteria às 9h30, primeiro barco às 10h',
                     obs='Comprem os bilhetes no guichê ao lado da ponte Gokurakubashi. O barco percorre o fosso interno em 20 minutos. Se faltarem lugares na primeira saída, sigam juntos a pé até a torre.',
                     bebe='CARRINHO C/ ESFORÇO', terreno='Antes de comprar, perguntem se os bebês podem embarcar e onde deixar os três carrinhos.')
        b['links'] = [['Horários do Gozabune', 'https://www.banpr.co.jp/大阪城御座船/']]
        r.trecho('c0', 'cs', [b], [r.pe('c0', 'goza', 1.85, 32, 'Contornem o jardim pelo oeste, rumo à ponte Gokurakubashi.'),
                                   r.pe('goza', 'cs', 0.55, 12, 'Atravessem a ponte até a praça da torre.')])
        r.hora('cs', '10:35', '11:30')
        r.a('cs')['obs'] = 'Vejam a fachada da torre e as pedras do portão Sakura. Reservem tempo para sair a pé do parque.'
        manha = 'Cheguem à bilheteria às 9h30 para o Gozabune das 10h. Depois, vejam o castelo por fora.'
    if 'chuva' in ativas:
        manha = 'Entrem no museu da torre até as 9h40. Os carrinhos ficam na portaria.'
        r.trecho('c0', 'cs', [], [r.pe('c0', 'cs', 1.9, 35, 'Sigam pelo portão Otemon e pelo portão Sakura até a torre.')])
        r.hora('cs', '09:40', '11:30')
        r.a('cs').update(nome='Museu da torre do Castelo de Osaka', ingresso=1200, horario='9h–18h',
                         bebe='CARRINHO C/ ESFORÇO', obs='Vejam as peças e os painéis sobre a história do castelo. O caminho da torre até Morinomiya fica a céu aberto.')
        r.p('cs')['alerta'] = 'Levem os cangurus. Se a fila estiver longa ou as escadas forem um problema, sigam para o shopping de Morinomiya.'
        r.p('np').pop('must', None)
        r.a('np')['obs'] = 'Usem os elevadores para visitar as lojas de brinquedos no 1º andar e a Tower Records no 4º. O jantar é no mesmo prédio.'
    if 'museu' in ativas:
        _museu(r)
        tarde = 'Almocem na Tenjinbashi-suji e visitem o Museu da Moradia às 14h. Amanhã vocês podem ir direto ao aeroporto.'
        nome = 'Museu da Moradia'
    elif 'umeda' in ativas:
        sky = r.visita('sky', 5, 'Umeda Sky Building', '14:10', '15:35', tipo='vista', area='Umeda',
                       ingresso=2000, horario='9h30–22h30', bebe='CARRINHO C/ ESFORÇO',
                       terreno='Levem os cangurus e perguntem à equipe como subir com os carrinhos.',
                       obs='A 173 m de altura, dá para ver o rio Yodo e os prédios de Osaka. Para pagar a tarifa de grupo, reservem antes. Saiam às 15h35 para chegar ao jantar sem pressa.')
        r.trecho('mo', 'np', [r.estacao('mor', 'Morinomiya (JR)', 34.6814, 135.534),
                               r.estacao('osa', 'Osaka (JR)', 34.7025, 135.4959), sky,
                               r.estacao('ume', 'Umeda (Midosuji)', 34.7025, 135.4983),
                               r.estacao('nan', 'Namba (Midosuji)', 34.6671, 135.5003)],
                 [r.pe('mo', 'mor', 0.46, 9), r.trem('mor', 'osa', 5.8, 12, 180, 'JR Loop', 'Via Kyobashi.'),
                  r.pe('osa', 'sky', 1.1, 20), r.pe('sky', 'ume', 1.3, 25),
                  _metro(r, 'ume', 'nan', 4.1, 10, 'Midosuji', 'Sigam no sentido de Nakamozu.', '#E5171F'), r.pe('nan', 'np', 0.7, 13)])
        r.hora('np', '16:35', '17:50')
        tarde = 'Almocem em Morinomiya e peguem o trem da JR até a estação Osaka. Saiam do mirante às 15h35.'
        nome = 'Umeda Sky'
    else:
        nome = 'Shinsaibashi' if 'shinsaibashi' in ativas or 'chuva' in ativas else 'Den Den Town'
        local = 'Dotonbori' if 'dotonbori' in ativas else 'Morinomiya'
        tarde = f'Depois do almoço em {local}, façam compras em {nome}.'
        _compras(r, local, nome)
    g['titulo'] = f'Castelo de Osaka, {nome} e despedida em Namba'
    g['resumo'] = f'{manha} {tarde} O jantar no Namba Parks é às 18h. Deixem as malas prontas antes de dormir.'


def _compras(r, local, nome):
    if local == 'Dotonbori':
        almoco = r.visita('dot', 7, 'Almoço em Dotonbori', '12:35', '13:35', tipo='comida', area='Namba',
                          obs='Reservem mesa para 13 perto da ponte Ebisubashi. Provem udon ou okonomiyaki e deem uma volta pela rua dos restaurantes.',
                          bebe='CARRINHO OK', terreno='Confirmem o espaço para os carrinhos na reserva.')
        r.a('dot')['periodo'] = 'Almoço'
        r.trecho('cs', 'p4', [r.p('mr'), r.estacao('nan', 'Namba (Midosuji)', 34.6671, 135.5003), almoco],
                 [r.pe('cs', 'mr', 1.45, 27), _metro(r, 'mr', 'nan', 5.5, 21, 'Chuo + Midosuji', 'Troquem em Hommachi.'),
                  r.pe('nan', 'dot', 0.4, 8), r.pe('dot', 'p4', 1.3, 24, 'Sigam para o sul pela Ebisubashi-suji e continuem a leste até as lojas de jogos.')])
    if nome == 'Shinsaibashi':
        lojas = r.visita('shi', 1, 'Compras em Shinsaibashi', '14:00', '15:35', tipo='compras', area='Shinsaibashi',
                         ponto=dict(lat=34.67335, lng=135.50137, gmaps='Shinsaibashi-suji Shopping Street'),
                         obs='Comecem pela Daimaru e pelo Parco. Percorram a galeria em direção ao canal e continuem pela Ebisubashi-suji.',
                         bebe='CARRINHO OK', terreno='Galerias planas e cobertas. A ponte fica ao ar livre.')
        final = r.pe('shi', 'np', 1.55, 30, 'Atravessem o canal pela ponte Ebisubashi e sigam para o sul até o Namba Parks.')
        if local == 'Dotonbori':
            r.trecho('dot', 'np', [lojas], [r.pe('dot', 'shi', 0.75, 15, 'Sigam pela galeria até a Daimaru.'), final])
        else:
            r.trecho('mr', 'np', [r.estacao('sh', 'Shinsaibashi (metrô)', 34.6752, 135.5008), lojas],
                     [_metro(r, 'mr', 'sh', 4.3, 12, 'Nagahori Tsurumi-ryokuchi', 'Direto, sentido Taisho.', '#A9C924'),
                      r.pe('sh', 'shi', 0.3, 6), final])
        r.hora('np', '16:10', '17:50')


def _museu(r):
    almoco = r.visita('tn', None, 'Almoço na Tenjinbashi-suji', '12:20', '13:40', tipo='comida', area='Kita',
                      ponto=dict(lat=34.7061, lng=135.5116, gmaps='Tenjinbashisuji 5-chome Shopping Street Osaka'),
                      foto='tenjinbashi', obs='Procurem udon ou soba perto da estação Temma. Depois do almoço, sigam para o norte pela galeria até o museu.',
                      bebe='CARRINHO OK', terreno='Galeria coberta, plana e larga.')
    r.a('tn')['periodo'] = 'Almoço'
    museu = r.visita('mu', 6, 'Osaka Museum of Housing and Living', '14:00', '15:15', area='Tenjinbashisuji 6-chome',
                     ingresso=600, horario='10h–17h', bebe='CARRINHO OK', terreno='Subam pelo elevador ao 8º andar. Perguntem onde deixar os carrinhos.',
                     obs='No 9º andar, caminhem pela reprodução de uma rua de Osaka dos anos 1830. Reparem nas fachadas quando anoitecer. No 8º, procurem as maquetes da cidade.')
    r.trecho('cs', 'np', [r.estacao('oj', 'Osakajokoen (JR)', 34.6886, 135.5345),
                           r.estacao('tm', 'Temma (JR)', 34.7048, 135.5122), almoco, museu,
                           r.estacao('tj', 'Tenjinbashisuji 6-chome', 34.7105, 135.5113),
                           r.estacao('ni', 'Nippombashi (Sakaisuji)', 34.667, 135.506)],
             [r.pe('cs', 'oj', 1.5, 28, 'Saiam pelo lado leste do parque, rumo à estação Osakajokoen.'),
              r.trem('oj', 'tm', 3.4, 7, 180, 'JR Loop', 'Via Kyobashi.'), r.pe('tm', 'tn', 0.25, 5),
              r.pe('tn', 'mu', 0.5, 10), r.pe('mu', 'tj', 0.15, 5),
              _metro(r, 'tj', 'ni', 5.4, 11, 'Sakaisuji', 'Sentido Tengachaya.', '#814721'),
              r.pe('ni', 'np', 1.2, 22, 'Caminhem em direção à estação Namba da Nankai e sigam as placas para o Namba Parks.')])
    r.hora('np', '16:05', '17:50')


def _parque(ativas, r):
    r.g['resumo'] = 'Na véspera, confiram a que horas o parque abre. Ao entrar, consultem no aplicativo o horário de acesso à Nintendo. Façam pausas com os bebês e jantem no CityWalk antes de voltar.'
    r.g['alternativas'][1].update(titulo='Antes de sair do parque', texto='Confiram o trem de volta por Nishikujo e deixem tempo para arrumar as malas antes de dormir. O voo é amanhã.')
    r.a('at')['obs'] = 'Confiram o tempo de espera e escolham juntos a próxima atração. Antes de mudar de área, parem para lanchar e cuidar dos bebês.'
    r.a('lu')['obs'] = 'Almocem perto da atração que acabaram de visitar. Peçam mesas próximas para os 13 e confirmem se dá para entrar com os carrinhos.'
    r.a('hp')['terreno'] = 'Percorram a vila com os carrinhos e perguntem à equipe onde deixá-los antes de entrar nas atrações.'
    r.a('nt')['obs'] = 'Escolham um restaurante no caminho até a estação e jantem antes de voltar a Bentencho. Amanhã vocês entregam o apartamento.'
    r.p('ni')['alerta'] = 'Cadastrem os ingressos no aplicativo e solicitem o mesmo horário para o grupo. O Studio Pass sozinho não garante acesso à área.'
    if 'nintendo-tarde' in ativas:
        r.hora('hp', '09:05', '11:25')
        r.hora('lu', '11:40', '12:50')
        r.hora('at', '13:00', '15:10')
        r.hora('ni', '15:30', '17:55')
        r.a('hp').update(periodo='Manhã', horario='Após a abertura', obs='Passeiem por Hogsmeade e vejam o castelo de Hogwarts. Confiram no aplicativo a hora marcada para a Nintendo.')
        r.a('ni')['periodo'] = 'Tarde'
        r.trecho('us', 'nt', [r.p(k) for k in ('hp', 'lu', 'at', 'ni')],
                 [r.pe('us', 'hp', 0.75, 15), r.pe('hp', 'lu', 0.6, 13), r.pe('lu', 'at', 0.38, 9),
                  r.pe('at', 'ni', 0.75, 16), r.pe('ni', 'nt', 1, 20)])
        r.g['resumo'] = 'Comecem por Harry Potter e almocem às 11h40. Vão juntos à Nintendo às 15h30, se o aplicativo confirmar esse horário. Jantem no CityWalk antes da volta a Bentencho.'


def _voo(ativas, r, universal):
    if 'aeroporto' in ativas:
        r.g.update(titulo='De Bentencho ao KIX e voo de volta',
                   resumo='Entreguem o apartamento até as 10h. Sigam com as malas para o KIX e almocem no Terminal 1. Organizem as compras e os documentos antes do voo das 18h55.')
        r.p('base')['hora'] = '09:35'
        r.hora('p1', '09:35', '10:00')
        r.a('p1')['obs'] = 'Antes de fechar a porta, confiram os documentos e contem as malas. Levem tudo para a estação Bentencho.'
        r.p('p1').pop('alerta', None)
        r.trecho('p1', 'p2', [], [r.pe('p1', 'p2', 0.6, 12)])
        r.hora('p2', '10:31', '11:33')
        r.p('p2')['tipo'] = 'evento'
        r.a('p2')['periodo'] = 'Manhã'
        r.p('p2')['alerta'] = 'A saída das 10h31 serve de referência. Confirmem o horário de abril na véspera e usem o próximo trem direto se houver atraso.'
        r.p('kx')['hora'] = '11:33'
        r.trecho('p2', 'kx', [], [r.trem('p2', 'kx', 51.8, 62, 1180, 'JR Kansai Airport Rapid', 'Direto para o KIX, carros 1 a 4.')])
        almoco = r.visita('kix', None, 'Almoço no Terminal 1', '11:50', '13:10', tipo='comida', area='KIX',
                          obs='Almocem na área pública do terminal. Se enviaram malas ao aeroporto, retirem tudo antes de passar pela alfândega. Confiram quando abre o balcão da companhia e aproveitem a espera para cuidar dos bebês.',
                          ponto=dict(lat=34.43433, lng=135.2442, gmaps='Kansai International Airport Terminal 1'),
                          foto='alt2', bebe='CARRINHO OK', terreno='Usem os elevadores entre os pisos do terminal.')
        r.a('kix')['periodo'] = 'Almoço'
        r.trecho('kx', 'fim', [almoco], [r.pe('kx', 'kix', 0.4, 8), r.pe('kix', 'fim', 0.2, 5, 'Sigam ao embarque internacional.')])
        return
    r.p('p1')['alerta'] = ('Perguntem ao anfitrião se podem deixar as malas depois do check-out. Se precisarem levá-las, sigam direto para o aeroporto.' if universal else
                            'Perguntem ao anfitrião se podem deixar as malas depois do check-out. Se ele ainda não tiver confirmado, dá para visitar o museu em 31/03 no lugar de Den Den Town.')
    r.a('mg')['obs'] = 'Voltem ao prédio para buscar as malas. Saiam até as 13h35 para a estação Bentencho.'
    for perna in r.g['pernas']:
        if perna['de'] == 'tn':
            perna['desc'] = 'Encerrem o almoço até as 12h25 e sigam juntos para a estação Temma.'
    if 'sem-malas' in ativas:
        r.g['resumo'] = 'Visitem o museu às 10h e almocem na Tenjinbashi-suji. Voltem de JR a Bentencho. Sigam da estação para o KIX e retirem as malas antes do voo das 18h55.'
        r.a('p1')['obs'] = 'Levem as mochilas e guardem os comprovantes de envio até a retirada das malas no KIX.'
        r.p('p1')['alerta'] = 'Confiram o balcão de retirada e o terminal no comprovante de envio.'
        r.hora('p2', '13:01', '13:59')
        r.p('kx')['hora'] = '13:59'
        r.p('p2')['alerta'] = 'O horário das 13h01 é uma estimativa. Em Bentencho, confiram o próximo trem direto até o KIX.'
        r.trecho('tn', 'p2', [], [r.pe('tn', 'tm', 0.25, 5),
                                 r.trem('tm', 'p2', 7.7, 15, 200, 'JR Loop', 'Sigam via Osaka e Nishikujo até Bentencho.')])
