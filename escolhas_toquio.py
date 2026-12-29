"""Escolhas do grupo em Tóquio, de 24 a 29 de março."""


def opcoes(n, universal):
    return {
        10: [
            dict(id='mermaid', nome='Mermaid Lagoon', alt=0,
                 texto='Das 12h15 às 13h45, dá para almoçar na Sebastian’s Calypso Kitchen e conhecer as atrações cobertas. Há trocador e sala de amamentação.'),
            dict(id='hatchobori', nome='Ir ao parque por Hatchobori', alt=3,
                 texto='Façam uma troca a menos na ida. O caminho inclui cinco minutos a pé pela rua e uma descida ao 4º subsolo.'),
            dict(id='voltar-cedo', nome='Voltar às 19h30', alt=2,
                 texto='Encerrem as atrações às 19h10 para chegar a Ojima por volta das 21h05. O show noturno pode ficar de fora.'),
        ],
        11: [
            dict(id='estudio-cedo', nome='Harry Potter às 10h', alt=0, grupo='fim-da-tarde',
                 texto='Escolham esta opção se conseguirem a sessão das 10h. Almocem dentro do estúdio e visitem o Shinjuku Gyoen à tarde.'),
            dict(id='ikebukuro', nome='Star Wars Store em Ikebukuro', alt=2, grupo='fim-da-tarde',
                 texto='Troquem o observatório, o Omoide Yokocho e o Godzilla por 50 minutos no PARCO. O jantar em Shinjuku continua às 19h25.'),
            dict(id='sem-observatorio', nome='Pular o observatório', grupo='fim-da-tarde',
                 texto='Fiquem mais 45 minutos no estúdio do Harry Potter. Sigam direto para os becos do Omoide Yokocho e o Godzilla.'),
        ],
        12: [
            dict(id='nakamise', nome='Fotografar a Nakamise de manhã cedo', alt=5,
                 texto='Saiam de Ojima às 6h55 para fotografar a rua antes de as lojas abrirem. Visitem o templo e voltem à Nakamise para as compras.'),
            dict(id='kaminarimon', nome='Subir ao mirante do Kaminarimon', alt=0,
                 texto='Antes do templo, vejam a Nakamise do alto por 20 minutos. O terraço é gratuito e tem elevador.'),
            dict(id='sem-kappabashi', nome='Pular Kappabashi', alt=3,
                 texto='Depois do almoço, sigam para as cerejeiras do Sumida Park e ganhem uma hora nas lojas do Solamachi.'),
            dict(id='aquario-sumida', nome='Trocar a Skytree pelo Aquário de Sumida', alt=1, grupo='torre',
                 texto='Visitem o aquário das 16h35 às 18h05. Confirmem as condições do ingresso da torre se já compraram.'),
            dict(id='galleria', nome='Subir até a Tembo Galleria', alt=2, grupo='torre',
                 texto='Incluam a passarela panorâmica na visita à Skytree, com ingresso combinado a partir de ¥3.000 por adulto.'),
        ],
        13: [
            dict(id='sem-toyosu', nome='Pular o mercado de Toyosu', alt=0,
                 texto='Depois do teamLab, caminhem até a estação Toyosu. O almoço no Tsukiji começa às 11h35.'),
            dict(id='sem-kabukiza', nome='Pular a fachada do Kabukiza',
                 texto='Sigam direto do Tsukiji para as lojas de Ginza. Ganhem dez minutos de compras.'),
            dict(id='hamarikyu', nome='Jardim Hamarikyu', grupo='ginza', alt=3,
                 texto='Troquem a Character Street pelo jardim. Saiam de Ginza às 15h e reservem 50 minutos para caminhar do jardim até o KITTE.'),
            dict(id='sumo-show', nome='Show de sumô às 15h30', grupo='ginza', alt=4,
                 texto='Troquem a Character Street e parte das compras pelo Tokyo Sumo Festival. Reservem a sessão de 90 minutos em Ginza.'),
            dict(id='sumo-treino', nome='Treino de sumô às 16h', grupo='ginza', alt=4,
                 texto='Troquem a Character Street por uma hora de treino no ringue em Ginza. Confirmem os lugares para as crianças.'),
        ],
        14: [
            dict(id='yodobashi', nome='Tarde coberta na Yodobashi-Akiba', alt=0,
                 texto='Se chover, aproveitem mais meia hora no museu e troquem o passeio pela Chuo-dori pelos nove andares da Yodobashi.'),
            dict(id='ciencias', nome='Museu Nacional de Ciências', alt=2,
                 texto='Troquem o Museu Nacional de Tóquio pela exposição de dinossauros e história natural, também em Ueno.'),
            dict(id='sem-ameyoko', nome='Pular a Ameyoko', alt=3,
                 texto='Peguem a JR de Ueno a Akihabara e almocem nos restaurantes da Yodobashi, com elevador para os carrinhos.'),
            dict(id='wagyu', nome='Jantar de wagyu em Ueno', alt=1,
                 texto='Reservem o rodízio das 18h30. Voltem de trem a Ueno depois das compras e contem chegar ao hotel por volta das 21h.'),
        ],
        15: [
            dict(id='yoyogi', nome='Yoyogi Park', alt=3, grupo='jardim',
                 texto='No lugar do jardim interno do santuário, vocês podem ver as cerejeiras do parque das 10h às 10h20. A entrada é gratuita.'),
            dict(id='sem-jardim', nome='Pular o jardim interno', grupo='jardim',
                 texto='Ganhem meia hora para visitar o santuário e percorrer o bosque com calma.'),
            dict(id='sem-takeshita', nome='Pular a Takeshita-dori', alt=2,
                 texto='Contornem a rua mais cheia do bairro a caminho do almoço. Mantenham a mesa das 11h15 na Sakura-tei.'),
            dict(id='tower-records', nome='Incluir a Tower Records',
                 texto='Das 2h15 em Shibuya, reservem 1h35 para o Parco, 10 minutos para caminhar e meia hora para os discos.'),
        ],
    }.get(n, [])


def aplicar(n, ativas, r, universal):
    if ativas:
        funcao = {10: _disney, 11: _shinjuku, 12: _asakusa,
                  13: _ginza, 14: _ueno, 15: _shibuya}.get(n)
        if funcao:
            funcao(ativas, r)


def _disney(ativas, r):
    cedo = 'voltar-cedo' in ativas
    resumo = []
    if 'hatchobori' in ativas:
        h = r.g['alternativas'][3]['ponto']
        r.trecho('p1', 'e4', [
            r.estacao('iwa', 'Iwamotocho (Toei Shinjuku)', 35.6956, 139.7753),
            r.estacao('aki', 'Akihabara (Metro Hibiya)', 35.6981, 139.7751),
            r.estacao('hat', 'Hatchobori (Hibiya e JR Keiyo)', h['lat'], h['lng']),
        ], [
            r.trem('p1', 'iwa', 7, 11, 539, 'Toei Shinjuku', 'Sigam no sentido Shinjuku. O valor inclui os três trens até Maihama.'),
            r.pe('iwa', 'aki', 0.4, 5, 'Atravessem a ponte em direção à estação Akihabara. A troca é pela rua.'),
            r.trem('aki', 'hat', 3.8, 9, 0, 'Metro Hibiya', 'Sigam no sentido Naka-meguro e desçam em Hatchobori.'),
            r.trem('hat', 'e4', 11.2, 14, 0, 'JR Keiyo', 'Desçam ao 4º subsolo e peguem o trem que para em Maihama.'),
        ])
        r.a('p1').update(obs='Peguem a Toei Shinjuku até Iwamotocho. Caminhem até Akihabara e sigam pela Hibiya até Hatchobori. A JR Keiyo leva a Maihama. Contem com 53 minutos e ¥539 por adulto.',
                         terreno='A troca em Akihabara inclui cinco minutos a pé pela rua. Em Hatchobori, procurem os elevadores até o 4º subsolo.')
        resumo.append('Na ida, troquem de trem em Akihabara e Hatchobori.')
    else:
        resumo.append('Na ida, troquem de trem em Morishita, Tsukishima e Shin-Kiba.')
    resumo.append('Comecem pelo Fantasy Springs.')
    if 'mermaid' in ativas:
        lagoa = r.visita('ml', 0, 'Mermaid Lagoon', '12:15', '13:45',
                         tipo='parque', area='DisneySea', bebe='CARRINHO OK',
                         horario='Confiram os horários no aplicativo.',
                         terreno='A área coberta e climatizada tem sala de amamentação e trocador.',
                         obs='Na Jumpin’ Jellyfish, as conchas sobem e descem. A criança precisa conseguir se manter sentada sozinha durante o passeio. Para a Blowfish Balloon Race e a Whirlpool, confiram com a equipe as regras para os bebês antes de entrar na fila.')
        r.p('p3')['comidas'] = ['O aplicativo mostra os horários de retirada do almoço.']
        lagoa['comidas'] = ['Na Sebastian’s Calypso Kitchen, vocês podem pedir o almoço pelo aplicativo da Disney e retirar a refeição no balcão.']
        lagoa['links'] = [['Sebastian’s Calypso Kitchen', 'https://www.tokyodisneyresort.jp/en/tds/restaurant/detail/468/'],
                          ['Regras da Jumpin’ Jellyfish', 'https://www.tokyodisneyresort.jp/en/tds/attraction/detail/239/']]
        r.trecho('p3', 'pt', [lagoa], [
            r.pe('p3', 'ml', 0.5, 10, 'Sigam as placas do Mermaid Lagoon.'),
            r.pe('ml', 'pt', 0.7, 15, 'Atravessem o Mysterious Island até o Mediterranean Harbor.'),
        ])
        r.p('pt').update(nome='Mediterranean Harbor e os outros portos', destino='o Mediterranean Harbor',
                         lat=35.6261, lng=139.8866, gmaps='Mediterranean Harbor Tokyo DisneySea',
                         texto='Consultem as filas no aplicativo antes de escolher entre Journey to the Center of the Earth, Toy Story Mania! e Tower of Terror.',
                         must=r.p('pt')['must'][1:])
        r.f['pt'] = r.f['alt2']
        r.hora('pt', '14:00', '19:10' if cedo else '20:20')
        r.trecho('pt', 'p4', [], [r.pe('pt', 'p4', 0.5, 10, 'Voltem à praça da entrada para pegar o monotrilho.')])
        resumo.append('Das 12h15 às 13h45, dá para almoçar no Mermaid Lagoon e conhecer as atrações cobertas antes de seguir para os outros portos.')
    if not cedo:
        r.g.update(titulo='Dia inteiro na DisneySea', resumo=' '.join(resumo + ['Saiam do parque às 20h40 para chegar a Ojima às 22h15.']))
        return
    r.a('p2')['duracao'] = '10h30 no parque'
    r.hora('p3', '09:15', '12:00')
    r.hora('pt', r.p('pt')['hora'], '19:10')
    r.p('pt')['texto'] += ' Terminem a última atração até as 19h10.'
    r.p('pt')['must'] = [s for s in r.p('pt')['must'] if 'Believe!' not in s]
    r.hora('p4', '19:30', '19:50')
    r.a('p4')['obs'] = 'Peguem o monotrilho até a estação Resort Gateway. Em Maihama, sigam pela JR Keiyo até Shin-Kiba.'
    r.p('p4')['alerta'] = 'Confiram o horário do show no aplicativo. A saída do parque fica marcada para as 19h30.'
    for pid, hora in zip(('e7', 'e8', 'e9', 'e10', 'e11', 'fim'),
                         ('20:00', '20:22', '20:38', '20:49', '21:01', '21:05')):
        r.p(pid)['hora'] = hora
    r.g.update(titulo='DisneySea até as 19h30',
               resumo=' '.join(resumo + ['Saiam às 19h30 para chegar ao hotel em Ojima por volta das 21h05.']))


def _shinjuku(ativas, r):
    if 'estudio-cedo' in ativas:
        r.trecho('e1', 'p3', [
            r.estacao('shinjuku', 'Shinjuku (Toei Shinjuku e Oedo)', 35.6889, 139.6995),
            r.p('e4'), r.p('hp'), r.p('e5'), r.p('e3'), r.p('p1'),
            r.estacao('kok', 'Kokuritsu-kyogijo (Toei Oedo)', 35.6797, 139.7144), r.p('e6'),
        ], [
            r.trem('e1', 'shinjuku', 12.3, 27, 377, 'Toei Shinjuku', 'A tarifa inclui a conexão até Toshimaen.'),
            r.trem('shinjuku', 'e4', 11.3, 20, 0, 'Toei Oedo', 'Peguem o trem para Hikarigaoka.'),
            r.pe('e4', 'hp', 0.4, 7, 'Sigam as placas do estúdio.'),
            r.pe('hp', 'e5', 0.4, 7),
            r.trem('e5', 'e3', 14, 23, 272, 'Toei Oedo', 'Sigam para Kokuritsu-kyogijo.'),
            r.pe('e3', 'p1', 0.7, 12, 'Entrem pelo Portão Sendagaya.'),
            r.pe('p1', 'kok', 0.7, 12, 'Saiam pelo mesmo portão.'),
            r.trem('kok', 'e6', 2.6, 6, 178, 'Toei Oedo', 'Desçam em Tochomae.'),
            r.pe('e6', 'p3', 0.3, 5, 'Sigam para a Torre Sul da prefeitura.'),
        ])
        for pid, hora in zip(('base', 'e1', 'e4', 'e5', 'e3', 'e6'),
                             ('08:30', '08:36', '09:35', '14:10', '14:33', '16:57')):
            r.hora(pid, hora)
        r.hora('hp', '10:00', '14:00')
        r.hora('p1', '14:50', '16:30')
        r.hora('p3', '17:05', '18:20')
        r.p('base')['alerta'] = 'Saiam às 8h30, ainda no horário de pico do metrô. Levem água e a comida dos bebês.'
        r.a('hp').update(periodo='Manhã', horario='Entrada às 10h. Visita de quatro horas, com almoço.')
        r.p('hp').update(alerta='Reservem a sessão das 10h. Façam as compras até as 14h. Quem sai do estúdio não pode voltar.',
                         comidas=['Almocem no Backlot Café, na metade do percurso. A cerveja amanteigada é sem álcool.',
                                  'O estúdio permite levar papinha, lanche para criança pequena, comida para quem tem alergia e bebidas em recipientes com tampa.'])
        r.g['passe']['texto'] = 'As quatro viagens da Toei somam ¥1.099 no cartão. Com o passe de ¥700, vocês economizam ¥399 por adulto. Comprem o passe na máquina da estação Ojima no próprio dia.'
        for compra in r.d.get('compras', {}).get('hp', []):
            compra['hora'] = '10:00'
        r.a('p1').update(periodo='Tarde', obs='O Shinjuku Gyoen tem cerca de mil cerejeiras de 65 espécies em 58 hectares. Elas florescem em semanas diferentes. Usem o Portão Sendagaya para entrar e sair. A entrada custa ¥500 por adulto e ¥250 para estudantes do ensino médio. Até 15 anos, a entrada é gratuita. Na portaria, a equipe revista as bolsas. Deixem em casa bebidas alcoólicas, bolas e barracas.')
        r.a('p3')['obs'] = 'Do 45º andar da prefeitura, a 202 m de altura, vocês têm uma vista de 360° de Tóquio. Cheguem às 17h05 para tentar ver o pôr do sol às 17h56. A espera pelo elevador costuma levar de 20 a 30 minutos.'
        r.g.update(titulo='Harry Potter pela manhã e cerejeiras no Shinjuku Gyoen',
                   resumo='Visitem o estúdio das 10h às 14h e almocem no Backlot Café. Entrem no parque às 14h50. Saiam pelo Portão Sendagaya às 16h30 para chegar ao observatório às 17h05.')
    elif 'ikebukuro' in ativas:
        sw = r.visita('sw', 2, 'Star Wars Store no Ikebukuro PARCO', '17:40', '18:30',
                      tipo='compras', area='Ikebukuro', horario='11h–21h', bebe='CARRINHO OK',
                      terreno='Peguem o elevador no prédio principal até o 6º andar.',
                      obs='Procurem o emblema da Millennium Falcon, exclusivo desta filial e sujeito a estoque. Entrem na fila do caixa às 18h15 para sair às 18h30.')
        r.trecho('hp', 'jt', [
            r.estacao('seibu', 'Toshimaen (Seibu)', 35.7421, 139.6479),
            r.estacao('ike', 'Ikebukuro (Seibu)', 35.7287, 139.7115), sw,
            r.estacao('jrike', 'Ikebukuro (JR)', 35.7302, 139.7112),
            r.estacao('shinjuku', 'Shinjuku (JR)', 35.6911, 139.7013),
        ], [
            r.pe('hp', 'seibu', 0.5, 10, 'Sigam para a estação da Seibu, ao lado da estação do metrô.'),
            r.trem('seibu', 'ike', 7.0, 17, 207, 'Seibu Toshima', 'Peguem o trem local direto para Ikebukuro.'),
            r.pe('ike', 'sw', 0.4, 12, 'Sigam as placas da saída leste e do prédio principal do PARCO.'),
            r.pe('sw', 'jrike', 0.2, 10, 'Desçam de elevador e sigam as placas da JR.'),
            r.trem('jrike', 'shinjuku', 4.8, 9, 199, 'JR Yamanote', 'Sentido Shinjuku e Shibuya.'),
            r.pe('shinjuku', 'jt', 0.45, 12, 'Usem a saída leste da estação de Shinjuku.'),
        ])
        r.p('jt').pop('compras', None)
        r.g['passe']['texto'] = 'As três viagens da Toei somam ¥816 no cartão. Com o passe de ¥700, vocês economizam ¥116 por adulto. Comprem o passe na máquina da estação Ojima no próprio dia. Paguem à parte ¥207 na Seibu e ¥199 na JR.'
        r.p('hp')['alerta'] = 'A entrada vale até as 13h30. Façam as compras na loja do estúdio até as 16h45. Depois da saída, o ingresso perde a validade.'
        r.g.update(titulo='Shinjuku Gyoen, Harry Potter e Star Wars em Ikebukuro',
                   resumo='Depois das cerejeiras e do estúdio, peguem a Seibu em Toshimaen. Visitem a Star Wars Store das 17h40 às 18h30 e voltem pela JR para o jantar das 19h25 em Shinjuku.')
    else:
        r.hora('hp', '13:00', '17:30')
        r.g['passe']['texto'] = 'As quatro viagens da Toei somam ¥1.088 no cartão. Com o passe de ¥700, vocês economizam ¥388 por adulto. Comprem o passe na máquina da estação Ojima no próprio dia.'
        r.p('hp')['alerta'] = 'Entrem até as 13h30. Aproveitem o tempo extra para a loja e saiam até as 17h30 pela porta principal.'
        r.p('e5')['hora'] = '17:44'
        r.trecho('e5', 'p4', [r.estacao('shinjuku', 'Shinjuku (Toei Oedo)', 35.6889, 139.6995)], [
            r.trem('e5', 'shinjuku', 11.3, 20, 272, 'Toei Oedo', 'Desçam em Shinjuku, uma estação depois de Tochomae.'),
            r.pe('shinjuku', 'p4', 0.85, 18, 'Caminhem pelo lado oeste da estação até os becos do Omoide Yokocho.'),
        ])
        r.g.update(titulo='Cerejeiras, Harry Potter e as ruas de Shinjuku',
                   resumo='Fiquem até as 17h30 no estúdio do Harry Potter. A Oedo leva a Shinjuku para conhecer o Omoide Yokocho e ver a cabeça do Godzilla antes do jantar.')


def _asakusa(ativas, r):
    notas = []
    cedo = 'nakamise' in ativas
    if cedo:
        r.hora('base', '06:55')
        r.hora('e1', '07:03')
        r.hora('e4', '07:30')
        foto = r.visita('cedo', 5, 'Nakamise e santuário de Asakusa', '07:40', '09:00',
                        ponto=dict(lat=35.71517, lng=139.79783, gmaps='Asakusa Shrine'), area='Asakusa',
                        bebe='CARRINHO OK', terreno='Sigam pelo calçadão até o pátio do templo.',
                        obs='Fotografem o Kaminarimon e as portas pintadas das lojas antes da abertura. O santuário fica à direita do salão principal do Sensoji.')
        r.trecho('e4', 'p1', [foto], [
            r.pe('e4', 'cedo', 0.6, 9, 'Atravessem o Kaminarimon e sigam pela Nakamise.'),
            r.pe('cedo', 'p1', 0.2, 5, 'Atravessem o pátio até o salão principal.'),
        ])
        r.a('p1')['nome'] = 'Templo Sensoji e compras na Nakamise'
        r.p('p1')['alerta'] = 'As lojas da Nakamise abrem por volta das 9h30. A rua costuma encher entre 11h e 16h. Voltem pelas laterais.'
        r.p('base')['alerta'] = 'Saiam às 6h55 para pegar o trem das 7h03 ou das 7h10. Das 7h40 às 8h40, fica mais difícil embarcar com os carrinhos.'
        notas.append('Peguem o trem das 7h03 para fotografar a Nakamise antes da abertura das lojas e visitar o santuário de Asakusa.')
    else:
        r.p('base')['alerta'] = 'Saiam às 8h35 e usem calçado confortável para a caminhada em Asakusa.'
    if 'kaminarimon' in ativas:
        vista = r.visita('terra', 0, 'Terraço do centro de turismo de Asakusa', '09:10', '09:30',
                         area='Asakusa', horario='9h–20h', bebe='CARRINHO OK',
                         terreno='Elevador até o 8º andar. O prédio tem fraldário.',
                         obs='Vejam do alto o caminho da Nakamise até o templo. A Skytree fica do outro lado do rio.')
        anterior = 'cedo' if cedo else 'e4'
        r.trecho(anterior, 'p1', [vista], [
            r.pe(anterior, 'terra', 0.6 if cedo else 0.2, 10 if cedo else 5),
            r.pe('terra', 'p1', 0.6, 12, 'Atravessem para o Kaminarimon e sigam pela Nakamise.'),
        ])
        r.hora('p1', '09:45', '11:20')
        notas.append('Subam ao terraço gratuito às 9h10 antes de seguir ao Sensoji pela Nakamise.')
    elif cedo:
        notas.append('Visitem o Sensoji e voltem às lojas antes do almoço na Hoppy-dori.')
    else:
        notas.append('Visitem o Sensoji e o santuário de Asakusa antes do almoço na Hoppy-dori.')
    if 'sem-kappabashi' in ativas:
        r.trecho('p2', 'p4', [], [r.pe('p2', 'p4', 0.65, 13, 'Caminhem em direção ao rio Sumida.')])
        r.hora('p4', '12:45', '14:25')
        r.p('e6')['hora'] = '14:35'
        r.hora('so', '14:50', '16:25')
        notas.append('Depois do almoço, aproveitem as cerejeiras até as 14h25 e as lojas do Solamachi a partir das 14h50.')
    else:
        notas.append('Passem em Kappabashi e atravessem o rio depois das cerejeiras do Sumida Park.')
    if 'aquario-sumida' in ativas:
        aq = r.visita('aq', 1, 'Aquário de Sumida', '16:35', '18:05',
                      area='Solamachi', ingresso=2700, horario='10h–20h nos dias úteis',
                      bebe='CARRINHO OK', terreno='Há elevadores e fraldário.',
                      obs='Visitem os tanques das águas-vivas e dos pinguins. Crianças de até 2 anos entram de graça. Confirmem os preços e o horário de março antes da compra.')
        r.trecho('so', 'p6', [aq], [
            r.pe('so', 'aq', 0.3, 10, 'Sigam para o 5º andar do lado oeste do Solamachi.'),
            r.pe('aq', 'p6', 0.3, 10, 'Voltem para a área de restaurantes do Solamachi.'),
        ])
        r.p('so')['alerta'] = 'Encerrem as compras até as 16h25 e sigam para o aquário.'
        notas.append('O aquário ocupa o horário do mirante. Jantem no Solamachi às 18h30.')
        r.g['titulo'] = 'Asakusa, cerejeiras e Aquário de Sumida'
    elif 'galleria' in ativas:
        r.a('p5').update(ingresso=3000, obs='Escolham o ingresso combinado para o Tembo Deck e a Tembo Galleria, a partir de ¥3.000 por adulto. Façam a subida extra antes do pôr do sol das 17h57.')
        r.p('p5')['must'] = ['Passarela da Tembo Galleria entre 445 e 451 m'] + r.p('p5')['must']
        notas.append('Na Skytree, o ingresso combinado dá acesso à Tembo Galleria.')
        r.g['titulo'] = 'Asakusa e a Tembo Galleria da Skytree'
    else:
        notas.append('Subam à Skytree às 16h30 para ver o pôr do sol.')
    r.g['resumo'] = ' '.join(notas)


def _ginza(ativas, r):
    cedo = 'sem-toyosu' in ativas
    direto = 'sem-kabukiza' in ativas
    if cedo:
        r.trecho('p1', 'e4', [], [r.pe('p1', 'e4', 1, 17, 'Voltem a pé à estação Toyosu e peguem a Yurakucho.')])
        r.p('e4').update(nome='Toyosu (Metro Yurakucho)', gmaps='Toyosu Station Tokyo Metro')
        r.hora('p3', '11:35', '12:50')
    if direto:
        r.trecho('p3', 'p5', [], [r.pe('p3', 'p5', 0.95, 19, 'Sigam direto para a Chuo-dori pela Harumi-dori.')])
    elif cedo:
        r.hora('p4', '13:00', '13:10')
    inicio = ('13:10' if direto else '13:20') if cedo else ('14:05' if direto else '14:15')
    fim = '16:30'
    destino = 'Tokyo Character Street'
    tarde = 'Sigam para a Character Street às 16h30.'
    if 'hamarikyu' in ativas:
        fim = '15:00'
        destino = 'Hamarikyu'
        jardim = r.visita('hama', 3, 'Jardim Hamarikyu', '15:25', '16:40',
                          tipo='parque', area='Shiodome', ingresso=300, horario='9h–17h. Última entrada às 16h30.',
                          bebe='CARRINHO OK', terreno='Caminhos de terra e cascalho. Usem o portão Otemon para entrar e sair.',
                          obs='Sigam até a lagoa de água salgada e a casa de chá na ilha. A maré da baía muda o nível da água.')
        r.trecho('p5', 'mk', [jardim], [
            r.pe('p5', 'hama', 1.3, 25, 'Sigam para o portão Otemon, perto do mercado Tsukiji.'),
            r.pe('hama', 'mk', 2.6, 50, 'Voltem pelo lado de Ginza e Yurakucho até a praça Marunouchi.'),
        ])
        tarde = 'Visitem o jardim das 15h25 às 16h40 e voltem a pé ao KITTE. Reservem 50 minutos para a volta.'
    elif {'sumo-show', 'sumo-treino'} & ativas:
        treino = 'sumo-treino' in ativas
        destino = 'treino de sumô' if treino else 'show de sumô'
        fim = '15:30' if treino else '15:00'
        sessao = '16:00' if treino else '15:30'
        detalhe = ('O treino dura uma hora. Confirmem a participação dos menores e os lugares para os bebês antes de reservar. O valor de referência é o preço de tabela do plano D.'
                   if treino else 'Vejam os combates e tirem fotos com os lutadores. O plano D inclui a entrada. A oferta online de ¥6.000 por adulto depende da sessão. O preço de tabela é ¥8.000.')
        sumo = r.visita('ginzasumo', 4, destino.capitalize() + ' no Tokyo Sumo Festival', sessao, '17:00',
                        tipo='espetaculo', area='Ginza', ingresso=8000 if treino else 6000,
                        horario='Reservem a sessão das 16h.' if treino else 'Reservem a sessão das 15h30.',
                        terreno='O espaço fica no subsolo B1 do Ginza Inz 1. Confirmem onde deixar os carrinhos.',
                        obs=detalhe + ' Crianças de até 3 anos entram de graça no colo.')
        sumo['links'] = [['Tokyo Sumo Festival', 'https://japan-sumo.jp/']]
        r.trecho('p5', 'mk', [sumo], [
            r.pe('p5', 'ginzasumo', 0.55, 12, 'Caminhem até o Ginza Inz 1. Reservem tempo para a entrada do grupo.'),
            r.pe('ginzasumo', 'mk', 1, 20, 'Sigam a pé pela região de Yurakucho até a praça Marunouchi.'),
        ])
        tarde = 'Saiam das lojas às ' + ('15h30 para o treino' if treino else '15h para o show') + '. Às 17h, caminhem até a Estação de Tóquio.'
    r.hora('p5', inicio, fim)
    r.a('p5')['obs'] = 'A Chuo-dori de Ginza costuma fechar aos carros até as 17h de sábado. Escolham as lojas prioritárias logo na chegada. Se chover, a avenida pode continuar aberta aos carros.'
    r.g.update(titulo='teamLab, Tsukiji, Ginza e ' + destino,
               resumo=('Do teamLab, sigam para o almoço das 11h35 no Tsukiji.' if cedo else 'Visitem o teamLab e o mercado de Toyosu antes de almoçar no Tsukiji às 12h30.')
               + ' As compras em Ginza começam às ' + inicio.replace(':', 'h') + '. ' + tarde + ' Jantem no KITTE às 18h25.')


def _ueno(ativas, r):
    ciencias = 'ciencias' in ativas
    almoco = 'sem-ameyoko' in ativas
    wagyu = 'wagyu' in ativas
    chuva = 'yodobashi' in ativas
    museu = 'Museu Nacional de Ciências' if ciencias else 'Museu Nacional de Tóquio'
    if ciencias:
        ciencia = r.visita('ciencia', 2, museu, '09:45', '11:30', tipo='museu',
                            area='Ueno', ingresso=630, horario='9h–17h', bebe='CARRINHO OK',
                            terreno='Usem os elevadores para circular entre os andares.',
                            obs='Procurem a baleia-azul na entrada e os esqueletos de dinossauros na Galeria Global. O ingresso cobre as exposições permanentes.')
        r.trecho('p1', 'p3', [ciencia], [
            r.pe('p1', 'ciencia', 0.4, 8), r.pe('ciencia', 'p3', 0.95, 18, 'Desçam pelo parque em direção à estação de Ueno.'),
        ])
    if almoco:
        anterior = 'ciencia' if ciencias else 'p2'
        mesa = r.visita('mesa', None, 'Almoço na Yodobashi-Akiba', '12:00', '12:55',
                        tipo='comida', area='Akihabara', horario='A partir das 11h', bebe='CARRINHO OK',
                        ponto=r.p('p5'), foto='alt0', terreno='Usem o elevador até o 8º andar.',
                        obs='Escolham um restaurante no 8º andar. Vejam se a casa consegue acomodar 13 pessoas antes de entrar na fila.')
        r.trecho(anterior, 'p4', [
            r.estacao('jrue', 'Ueno (JR)', 35.7138, 139.7772),
            r.estacao('jraki', 'Akihabara (JR)', 35.6984, 139.773),
            mesa,
        ], [
            r.pe(anterior, 'jrue', 0.5 if ciencias else 0.8, 10 if ciencias else 14, 'Entrem pela saída do parque.'),
            r.trem('jrue', 'jraki', 1.6, 4, 155, 'JR Yamanote', 'Sentido Tóquio. Desçam em Akihabara, depois de Okachimachi.'),
            r.pe('jraki', 'mesa', 0.15, 6, 'Sigam pela saída central até a Yodobashi.'),
            r.pe('mesa', 'p4', 0.4, 9, 'Voltem para a Chuo-dori.'),
        ])
    if chuva:
        r.hora('ciencia' if ciencias else 'p2', '09:45', '12:00')
        if almoco:
            r.trecho('jraki', 'p4', [], [r.pe('jraki', 'p4', 0.15, 6, 'Sigam pela saída central até a Yodobashi.')])
        else:
            r.hora('p3', '12:20', '13:20')
            r.trecho('p3', 'p4', [], [r.pe('p3', 'p4', 1.2, 20, 'Sigam junto à linha da JR até a saída central de Akihabara.')])
        r.hora('p4', '12:30' if almoco else '13:40', '17:05')
        yodo = r.g['alternativas'][0]['ponto']
        r.p('p4').update(lat=yodo['lat'], lng=yodo['lng'], gmaps=yodo['gmaps'], foto=yodo['foto'],
                         compras=['Eletrônicos, brinquedos e jogos na Yodobashi-Akiba'],
                         comidas=['Os restaurantes ficam no 8º andar.'])
        r.f['p4'] = r.f['alt0']
        r.a('p4').update(nome='Almoço e compras na Yodobashi-Akiba' if almoco else 'Tarde na Yodobashi-Akiba',
                         periodo='Tarde', bebe='CARRINHO OK', horario='Confiram os horários das lojas no guia do dia.',
                         terreno='A loja tem elevadores grandes, corredores largos e fraldário.',
                         obs=('Antes das compras, subam ao 8º andar. Confiram se o restaurante acomoda 13 pessoas antes de entrar na fila. ' if almoco else '')
                         + 'Se chover, os carros podem continuar circulando na Chuo-dori. Aproveitem a tarde para conhecer os nove andares da Yodobashi ao lado da estação.')
        r.a('p5')['nome'] = 'Despacho das caixas e conferência das compras'
        r.trecho('p4', 'p5', [], [r.pe('p4', 'p5', 0, 5, 'Juntem as compras e as notas antes de sair da loja.')])
    if wagyu:
        jantar = r.visita('wagyu', 1, 'Rodízio de wagyu no Nikuya no Daidokoro', '18:30', '20:10',
                          tipo='comida', area='Ueno', horario='Reserva sugerida às 18h30',
                          terreno='Confirmem o acesso com os carrinhos e a sala para o grupo ao reservar.',
                          obs='Reservem para 13 pelo telefone 050-5486-8158. O rodízio de 100 minutos custa cerca de ¥6.000 por adulto. O valor da refeição fica fora da soma de ingressos e transporte.')
        r.trecho('p5', 'e5', [
            r.estacao('aki', 'Akihabara (JR)', 35.6984, 139.773),
            r.estacao('ueno', 'Ueno (JR)', 35.7138, 139.7772), jantar,
            r.estacao('okachi', 'Ueno-okachimachi (Toei Oedo)', 35.708, 139.7733),
            r.estacao('mori', 'Morishita (Toei Oedo e Shinjuku)', 35.6881, 139.7973),
        ], [
            r.pe('p5', 'aki', 0.15, 5),
            r.trem('aki', 'ueno', 1.6, 4, 155, 'JR Yamanote', 'Sentido Ueno e Ikebukuro.'),
            r.pe('ueno', 'wagyu', 0.45, 10, 'Usem a saída Shinobazu.'),
            r.pe('wagyu', 'okachi', 0.5, 12, 'Caminhem para o sul até a linha Oedo.'),
            r.trem('okachi', 'mori', 4, 11, 220, 'Toei Oedo', 'Em Morishita, sigam as placas da linha Shinjuku.'),
            r.trem('mori', 'e5', 4.4, 8, 0, 'Toei Shinjuku', 'Peguem o trem local no sentido Motoyawata. A tarifa inclui a conexão.'),
        ])
        r.hora('e5', '20:55')
        r.hora('fim', '21:00')
    r.g.update(titulo='Cerejeiras em Ueno, ' + museu + ' e Akihabara',
               resumo='Depois das cerejeiras, visitem o ' + museu + (' até o meio-dia. ' if chuva else ' até as 11h30. ')
               + ('Peguem a JR para o almoço na Yodobashi.' if almoco else 'Almocem na Ameyoko e caminhem até Akihabara.')
               + (' Passem a tarde na Yodobashi-Akiba e separem as caixas para o despacho às 17h10.' if chuva else '')
               + (' Às 17h55, voltem a Ueno para o rodízio de wagyu.' if wagyu else ' Terminem as compras às 17h55 e jantem na Yodobashi.'))


def _shibuya(ativas, r):
    parque = 'yoyogi' in ativas
    sem_jardim = 'sem-jardim' in ativas
    sem_rua = 'sem-takeshita' in ativas
    discos = 'tower-records' in ativas
    if parque:
        gramado = r.visita('yoyogi', 3, 'Yoyogi Park', '10:00', '10:20',
                           tipo='parque', area='Harajuku', horario='Aberto o dia inteiro', bebe='CARRINHO OK',
                           terreno='A entrada de Harajuku fica no caminho de volta à estação.',
                           obs='Nas alamedas junto ao gramado, vocês podem passear com os carrinhos e fotografar as cerejeiras.')
        r.trecho('p1', 'p2', [gramado], [
            r.pe('p1', 'yoyogi', 1.45, 25, 'Voltem pelo caminho sul e sigam para a entrada do parque.'),
            r.pe('yoyogi', 'p2', 1, 18, 'Voltem pela estação Harajuku até a entrada da Takeshita-dori.'),
        ])
        r.hora('p2', '10:40', '11:10')
    elif sem_jardim:
        r.trecho('p1', 'p2', [], [r.pe('p1', 'p2', 1.35, 25, 'Voltem pelo bosque em direção à estação de Harajuku.')])
        r.hora('p1', '09:00', '10:05')
        r.a('p1')['obs'] = 'Visitem o pátio e os portões do santuário. Aproveitem a meia hora extra no bosque para caminhar devagar com os carrinhos.'
    if sem_rua:
        if sem_jardim:
            r.hora('base', '08:20')
            r.hora('e1', '08:26')
            r.hora('e3', '09:04')
            r.hora('p1', '09:20', '10:25')
        anterior = 'yoyogi' if parque else ('p1' if sem_jardim else 'gy')
        r.trecho(anterior, 'al', [], [
            r.pe(anterior, 'al', 2.1 if sem_jardim else 1.8, 40 if sem_jardim else 35,
                 'Passem pela estação Harajuku e sigam por Omotesando até a Meiji-dori. Caminhem para o norte até a Sakura-tei.'),
        ])
    if discos:
        r.a('p4').update(nome='Shibuya Parco e Tower Records',
                         obs='Visitem primeiro a Nintendo TOKYO e o Pokémon Center no 6º andar do Parco. Saiam às 15h35 e caminhem cerca de 300 m até a Tower Records. Das 15h45 às 16h15, procurem os CDs e vinis.')
        r.p('p4').update(must=['Nintendo TOKYO e Pokémon Center Shibuya', 'CDs e vinis na Tower Records'],
                         compras=['Deixem a personalização de camisetas para outra visita se a retirada passar das 15h30.'],
                         alerta='Paguem as compras da Tower Records até as 16h15 para chegar ao Hachiko às 16h25.')
        r.trecho('p4', 'p5', [], [r.pe('p4', 'p5', 0.5, 10, 'Da Tower Records, desçam em direção à estação e atravessem o cruzamento até o Hachiko.')])
    r.g.update(titulo='Meiji Jingu, Harajuku e compras em Shibuya',
               resumo='Visitem o Meiji Jingu' + (' e o Yoyogi Park' if parque else '' if sem_jardim else ' e o jardim interno')
               + ('. Sigam direto para a Sakura-tei.' if sem_rua else '. Percorram a Takeshita-dori antes do almoço.')
               + ' A mesa na Sakura-tei fica para as 11h15. Depois de Omotesando, '
               + ('visitem o Parco e a Tower Records' if discos else 'aproveitem as 2h15 no Shibuya Parco')
               + '. Passem pelo Hachiko às 16h25 e cheguem à entrada do Shibuya Sky às 16h45.')
