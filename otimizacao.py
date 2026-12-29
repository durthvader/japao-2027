# -*- coding: utf-8 -*-
"""Aplica otimizacao.json sobre o roteiro consolidado, em memória.

A planilha, o dados.json e o mapa/pontos.json guardam o programa consolidado em
06/10/2026 e não são reescritos. O otimizacao.json descreve só os dias que mudaram:
cada parada ou atividade aponta para a que já existe ("usa": "2027-03-21/p5") e traz
apenas o que é diferente. Para voltar um conjunto de dias ao programa anterior, troque
o pacote correspondente para false e gere o site de novo: as compras do ingressos.json
acompanham. O resto do arquivo são correções de horário, trajeto e texto e vale sempre.

Chaves do otimizacao.json:
  pacotes          liga e desliga cada conjunto: osaka (16, 17 e 31/03 e 01/04), kyoto (18 a 21/03)
  mudancas         o que trocou de dia e por quê, para a planilha do exportar_xlsx.py;
                   sem "tipo" é mover, e sem "quando" é dezembro de 2026
  dias             programa completo dos dias reorganizados; sem "pacote", vale sempre
  correcoes        campos de uma atividade que continua no mesmo dia
  correcoesPernas  campos de um trecho do mapa que continua no mesmo dia; num dia
                   reorganizado, só valem com o pacote desligado
  correcoesParadas campos de uma parada do mapa que continua no mesmo dia
  paradasNovas     parada que entra no meio de um trecho ("entre") e os trechos que ficam no lugar dele
  textosDia        título, resumo ou passe de um dia que continua igual
  nomes            nome antigo -> nome mostrado no site
  textos           texto final de cada parada: obs, horario e terreno vão para a atividade;
                   alerta, must, comidas e compras, para a parada. null apaga o campo. Numa
                   parada sem atividade, como um jantar, obs é o texto que a página mostra
  textosPernas     instrução de um trecho ("de>para"). null apaga
  destinos         nome da parada dentro de uma instrução ("Caminhe até o Shitennoji"), com artigo
  textosAlternativas  título, texto, tipo ou refs de uma alternativa, pela posição. null retira
  voos, voosNotas  observação de cada voo e notas de conexão
  notasFora        notas gerais que ganharam página própria
  trocas           pares de texto aplicados depois da camada de apresentação
  notas            notas do roteiro que dependem dos dias reorganizados
  resumo           notas do quadro de totais, usadas quando nenhuma tarifa está pendente

Uma correção ou troca que não encontra o texto original interrompe a geração: é o
sinal de que a fonte mudou e a revisão precisa ser refeita.
"""
import copy, io, json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(BASE, 'otimizacao.json')
DIAS_UNIVERSAL = ('2027-03-30', '2027-03-31')
CARTOES = os.path.join(BASE, 'fotos', 'cartoes.json')
TAXA_IENE = 0.033
# marcadores que a planilha usava dentro do texto; a página já mostra o tipo de cada aviso
MARCAS = re.compile('[\u26a0\U0001f6d2\U0001f4b4\U0001f4cd\U0001f35c]\ufe0f?\\s*')

# a grafia varia na planilha; o parâmetro checkout= dos links de reserva fica como está
CHECKOUT = re.compile(r'\b([Cc])heckout\b(?!=)')


def carregar(universal=False):
    if not os.path.exists(ARQ):
        return None
    cfg = json.loads(io.open(ARQ, encoding='utf-8').read())
    if universal:
        with io.open(os.path.join(BASE, 'universal.json'), encoding='utf-8') as arquivo:
            dias = json.load(arquivo)
        if set(dias) != set(DIAS_UNIVERSAL):
            raise SystemExit('universal.json precisa dos programas de 30 e 31/03.')
        cfg['dias'].update(dias)
        # As duas agendas chegam completas. Os complementos por parada do
        # programa normal podem se referir a outros locais com o mesmo id.
        for chave in ('textosDia', 'textos', 'textosPernas', 'textosAlternativas', 'destinos'):
            for data in dias:
                cfg.get(chave, {}).pop(data, None)
        for chave in ('correcoes', 'correcoesParadas', 'correcoesPernas', 'paradasNovas'):
            cfg[chave] = [c for c in cfg.get(chave, []) if c['dia'] not in dias]
    cfg['notas'] = escolher(cfg.get('notas', {}), fora=set(), universal=universal)
    return cfg


def _ligado(cfg, pacote):
    """Sem pacote, vale sempre. Com uma lista, todos precisam estar ligados."""
    nomes = pacote if isinstance(pacote, list) else [pacote]
    return all(cfg['pacotes'][p] for p in nomes if p)


def _novo(cfg, data):
    """True se o dia está com o programa novo, False se o pacote dele está desligado e
    None se o dia não tem programa novo."""
    d = cfg['dias'].get(data)
    return _ligado(cfg, d.get('pacote')) if d else None


def escolher(o, fora=None, universal=False):
    """Lê o ingressos.json e o paginas.json conforme os pacotes ligados.

    Um item pode trazer "anterior": {"pacote": "osaka", ...}, com os campos do programa
    anterior, ou uma lista deles. Eles só entram quando o pacote está em false. Com
    "retirar": true, o item só existe no programa novo e sai da lista nesse caso.
    "universal" altera campos quando o grupo escolhe o parque. Um item com
    "soUniversal": true só aparece na lista com o parque.
    """
    if fora is None:
        fora = {p for p, ligado in (carregar() or {}).get('pacotes', {}).items() if not ligado}
    if isinstance(o, list):
        itens = [escolher(x, fora, universal) for x in o]
        return [x for x in itens if not (isinstance(x, dict) and x.get('retirar'))]
    if not isinstance(o, dict):
        return o
    if o.get('soUniversal') and not universal:
        return {'retirar': True}
    novo = {k: v for k, v in o.items() if k not in ('anterior', 'universal', 'soUniversal')}
    antes = o.get('anterior', [])
    for campos in antes if isinstance(antes, list) else [antes]:
        if campos['pacote'] in fora:
            novo.update((k, v) for k, v in campos.items() if k != 'pacote')
    if universal:
        novo.update(o.get('universal', {}))
    return {k: escolher(v, fora, universal) for k, v in novo.items()}


def _dia(djs, data):
    for d in djs['dias']:
        if d['data'] == data:
            return d
    raise SystemExit('otimizacao.json: dia inexistente %s' % data)


def _atividade(dia, pedaco):
    achou = [a for a in dia['atividades'] if pedaco.lower() in a['nome'].lower()]
    if len(achou) != 1:
        raise SystemExit('otimizacao.json: "%s" casa com %d atividades em %s'
                         % (pedaco, len(achou), dia['data']))
    return achou[0]


def _mesclar(origem, campos):
    novo = copy.deepcopy(origem)
    for k, v in campos.items():
        if k in ('usa', 'fotoDe'):
            continue
        if v is None and k not in ('ingresso', 'transp', 'custo', 'min', 'km'):
            novo.pop(k, None)
        else:
            novo[k] = copy.deepcopy(v)
    return novo


def _distribuir_pernas(atividades, paradas, pernas, tarifas=True):
    """Leva para cada atividade o deslocamento que chega até ela.

    As pernas estão na ordem do percurso. O que sobra depois da última atividade é a
    volta para a hospedagem e entra na conta dela. Uma parada com "sai" é o embarque de
    um transfer: o trem ou ônibus que parte dali conta para ela até a estação indicada,
    e não para a próxima atividade. A página do dia usa o mesmo campo para desenhar o
    trajeto dentro da parada. Sem tarifas, o valor de transporte da atividade fica
    como está.
    """
    dona, sai = {}, {}
    for p in paradas:
        if p.get('ativ'):
            dona[p['id']] = next(a for a in atividades if p['ativ'].lower() in a['nome'].lower())
        if p.get('sai'):
            sai[p['id']] = p['sai']
    zero = {'km': 0.0, 'min': 0, 'pe': 0}
    if tarifas:
        zero['transp'] = 0
    for a in atividades:
        a.update(zero)
    monte, ultima, partida, ate = dict(zero), atividades[0], None, None

    def somar(alvo, parte):
        for k in parte:
            alvo[k] = round(alvo[k] + parte[k], 2)

    for g in pernas:
        if g['de'] in dona:
            ate = sai.get(g['de'])
            partida = dona[g['de']] if ate else None
        parte = {'km': g.get('km') or 0, 'min': 0, 'pe': 0}
        parte['pe' if g['modo'] == 'pe' else 'min'] = g.get('min') or 0
        if tarifas:
            parte['transp'] = g.get('custo') or 0
        somar(partida if partida and g['modo'] != 'pe' else monte, parte)
        if g['para'] == ate:
            partida = None
        if g['para'] in dona:
            ultima = dona[g['para']]
            somar(ultima, monte)
            monte = dict(zero)
    somar(ultima, monte)


def aplicar(djs, geo, fotos, cfg=None):
    """Troca o programa dos dias reorganizados. Roda antes da camada de apresentação."""
    if cfg is None:
        cfg = carregar()
    if not cfg:
        return
    djs0, geo0, fotos0 = copy.deepcopy(djs), copy.deepcopy(geo), dict(fotos)

    for data, novo in cfg.get('dias', {}).items():
        if not _novo(cfg, data):
            continue
        dia = _dia(djs, data)

        atividades = []
        for a in novo['atividades']:
            if 'usa' in a:
                de, pedaco = a['usa'].split('/', 1)
                # o caminho da planilha é o do dia antigo; _caminhos() preenche o novo
                atividades.append(_mesclar(dict(_atividade(_dia(djs0, de), pedaco),
                                                de='', como=''), a))
            else:
                atividades.append(_mesclar({
                    'area': '', 'de': '', 'como': '', 'ingresso': None, 'horario': '—',
                    'duracao': '—', 'bebe': '—', 'terreno': '—', 'obs': '—'}, a))

        for k in [k for k in fotos if k.startswith(data + '-')]:
            del fotos[k]
        paradas = []
        for p in novo['paradas']:
            if 'usa' in p:
                de, pid = p['usa'].split('/', 1)
                origem = next((x for x in geo0[de]['paradas'] if x['id'] == pid), None)
                if origem is None:
                    raise SystemExit('otimizacao.json: parada inexistente %s' % p['usa'])
                feita = _mesclar(origem, p)
                foto = p.get('fotoDe', '%s-%s' % (de, pid))
            else:
                feita, foto = _mesclar({}, p), p.get('fotoDe')
            if foto and foto in fotos0:
                fotos['%s-%s' % (data, feita['id'])] = fotos0[foto]
            paradas.append(feita)

        alternativas = []
        for i, x in enumerate(novo.get('alternativas', [])):
            foto = x.get('fotoDe')
            if 'usa' in x:
                de, alt = x['usa'].split('/', 1)
                feita = _mesclar(geo0[de]['alternativas'][int(alt[3:])], x)
                foto = foto or '%s-%s' % (de, alt)
            else:
                feita = _mesclar({}, x)
            if foto and foto in fotos0:
                fotos['%s-alt%d' % (data, i)] = fotos0[foto]
            alternativas.append(feita)

        pernas = copy.deepcopy(novo['pernas'])
        g = {'titulo': novo['titulo'], 'resumo': novo['resumo'], 'centro': novo['centro'],
             'zoom': novo['zoom'], 'paradas': paradas, 'pernas': pernas,
             'alternativas': alternativas}
        if novo.get('passe'):
            g['passe'] = novo['passe']
        geo[data] = g

        _distribuir_pernas(atividades, paradas, pernas)
        dia['atividades'] = atividades
        dia['livre'] = False
        for campo in ('base',):
            if novo.get(campo):
                dia[campo] = novo[campo]

    for c in cfg.get('correcoes', []):
        _atividade(_dia(djs, c['dia']), c['atividade']).update(c['campos'])
    for c in cfg.get('correcoesPernas', []):
        if _novo(cfg, c['dia']):
            continue        # os trechos do programa novo já vêm completos em "dias"
        alvo = [g for g in geo[c['dia']]['pernas'] if g['de'] == c['de'] and g['para'] == c['para']]
        if len(alvo) != 1:
            raise SystemExit('otimizacao.json: trecho %s > %s casa com %d em %s'
                             % (c['de'], c['para'], len(alvo), c['dia']))
        alvo[0].update(c['campos'])
    for c in cfg.get('correcoesParadas', []):
        alvo = [p for p in geo[c['dia']]['paradas'] if p['id'] == c['id']]
        if len(alvo) != 1:
            raise SystemExit('otimizacao.json: parada %s casa com %d em %s'
                             % (c['id'], len(alvo), c['dia']))
        alvo[0].update(c['campos'])
    for n in cfg.get('paradasNovas', []):
        de, para = n['entre']
        g = geo[n['dia']]
        i = [k for k, x in enumerate(g['pernas']) if x['de'] == de and x['para'] == para]
        if len(i) != 1:
            raise SystemExit('otimizacao.json: trecho %s > %s casa com %d em %s'
                             % (de, para, len(i), n['dia']))
        g['pernas'][i[0]:i[0] + 1] = copy.deepcopy(n['pernas'])
        depois = next(k for k, p in enumerate(g['paradas']) if p['id'] == de)
        g['paradas'].insert(depois + 1, copy.deepcopy(n['parada']))
    for data, campos in cfg.get('textosDia', {}).items():
        for k, v in campos.items():
            if v is None:
                geo[data].pop(k, None)
            else:
                geo[data][k] = v

    # nos dias sem programa novo, distância e tempo das atividades vinham de uma conta
    # anterior à do mapa; passam a sair dos mesmos trechos que a página do dia mostra.
    for dia in djs['dias']:
        if _novo(cfg, dia['data']):
            continue
        g = geo.get(dia['data'])
        if g and g.get('pernas') and any(p.get('ativ') for p in g['paradas']):
            _distribuir_pernas(dia['atividades'], g['paradas'], g['pernas'], tarifas=False)

    import ajustes
    for dia in djs['dias']:
        ajustes._recalcular(dia)
        g = geo.get(dia['data'])
        if isinstance(g, dict) and 'pernas' in g:
            dia['total']['km_pe'] = round(sum(
                (p.get('km') or 0) if p.get('modo') == 'pe' else (p.get('kmPeEstimado') or 0)
                for p in g['pernas']), 1)
            dia['total']['transportePendente'] = dia['total']['transportePendente'] or any(
                'custo' in p and p['custo'] is None for p in g['pernas'])
    ajustes._refazer_resumo(djs, False)


def _trocar(o, pares, usados):
    if isinstance(o, dict):
        return {k: _trocar(v, pares, usados) for k, v in o.items()}
    if isinstance(o, list):
        return [_trocar(x, pares, usados) for x in o]
    if isinstance(o, str):
        for de, para in pares:
            if de in o:
                usados.add(de)
                o = o.replace(de, para)
        return CHECKOUT.sub(lambda m: m.group(1) + 'heck-out', MARCAS.sub('', o))
    return o


def _textos(djs, geo, cfg):
    """Escreve os textos finais das paradas. Num dia reorganizado cujo pacote está desligado
    as paradas são outras, então os textos dele também ficam de fora."""
    da_atividade = ('obs', 'horario', 'terreno')
    da_parada = ('alerta', 'must', 'comidas', 'compras')
    for data, paradas in cfg.get('textos', {}).items():
        if _novo(cfg, data) is False:
            continue
        dia = _dia(djs, data)
        for pid, campos in paradas.items():
            p = next((x for x in geo[data]['paradas'] if x['id'] == pid), None)
            if p is None:
                raise SystemExit('otimizacao.json: texto para parada inexistente %s/%s' % (data, pid))
            a = next((x for x in dia['atividades'] if x['nome'] == p.get('ativ')), None)
            for k, v in campos.items():
                if k in da_atividade and a is not None:
                    a[k] = v or '—'
                elif k == 'obs' and v:
                    p['texto'] = v
                elif k in da_parada and v:
                    p[k] = v
                elif k in da_parada:
                    p.pop(k, None)
                else:
                    raise SystemExit('otimizacao.json: campo %s sem destino em %s/%s' % (k, data, pid))
    for data, trechos in cfg.get('textosPernas', {}).items():
        if _novo(cfg, data) is False:
            continue
        for par, texto in trechos.items():
            de, para = par.split('>')
            alvo = [g for g in geo[data]['pernas'] if g['de'] == de and g['para'] == para]
            if not alvo:
                raise SystemExit('otimizacao.json: texto para trecho inexistente %s %s' % (data, par))
            for g in alvo:
                g.pop('nota', None)
                g.pop('desc', None)
                if texto:
                    g['desc'] = texto
    for data, nomes in cfg.get('destinos', {}).items():
        if _novo(cfg, data) is False:
            continue
        for pid, nome in nomes.items():
            p = next((x for x in geo[data]['paradas'] if x['id'] == pid), None)
            if p is None:
                raise SystemExit('otimizacao.json: destino para parada inexistente %s/%s' % (data, pid))
            p['destino'] = nome


def _alternativas(geo, cfg):
    for data, trocas in cfg.get('textosAlternativas', {}).items():
        if _novo(cfg, data) is False:
            continue
        alts = geo[data]['alternativas']
        for i in sorted((int(k) for k in trocas), reverse=True):
            if i >= len(alts):
                raise SystemExit('otimizacao.json: alternativa inexistente %s/%d' % (data, i))
            campos = trocas[str(i)]
            if campos is not None:
                alts[i].update(campos)
            elif i == len(alts) - 1:
                # só a última pode sair: as fotos são ligadas às alternativas pela posição
                alts.pop()
            else:
                raise SystemExit('otimizacao.json: alternativa %s/%d não é a última' % (data, i))


def _caminhos(atividades, paradas, pernas):
    """De onde o grupo vem e como, nas atividades do programa novo que não dizem isso.

    Sai dos trechos do mapa, desde a última parada que não é estação. Num transfer, que tem
    "sai", o caminho é o do próprio trem ou ônibus. A página do dia mostra os trechos; estes
    dois campos são as colunas De e Como da planilha exportada.
    """
    por_id, feitas = {p['id']: p for p in paradas}, set()

    def trecho(ini, fim):
        passos = ['%d min a pé' % g['min'] if g['modo'] == 'pe'
                  else '%s (%d min)' % ((g.get('linha') or g['modo']).replace('Ônibus', 'ônibus'),
                                        g['min'])
                  for g in pernas[ini:fim] if g.get('min')]
        if len(passos) > 1:
            passos = [', '.join(passos[:-1]), passos[-1]]
        return ' e '.join(passos) or 'no mesmo prédio'

    def indice(campo, pid):
        return next((i for i, g in enumerate(pernas) if g[campo] == pid), None)

    for p in paradas:
        if not p.get('ativ'):
            continue
        a = next(x for x in atividades if x['nome'] == p['ativ'])
        fim = indice('para', p['id'])
        if fim is None or id(a) in feitas:
            continue
        feitas.add(id(a))
        ini = fim
        while ini and por_id[pernas[ini]['de']].get('tipo') == 'estacao' \
                and pernas[ini - 1]['para'] == pernas[ini]['de']:
            ini -= 1
        origem = por_id[pernas[ini]['de']]
        if origem.get('sai') and indice('de', origem['sai']) in range(ini, fim + 1):
            ini = indice('de', origem['sai'])
            origem = por_id[origem['sai']]
        como = trecho(ini, fim + 1)
        if p.get('sai'):
            como = trecho(indice('de', p['id']), indice('para', p['sai']) + 1)
        a['de'] = a.get('de') or (origem.get('ativ') or origem.get('nome') or '').split(', ')[0]
        a['como'] = a.get('como') or como


def finalizar(djs, geo, anteriores=(), cfg=None, universal=False):
    """Nomes, textos e notas. Roda depois da camada de apresentação.

    Em "anteriores" vêm os nomes do programa consolidado: um deles pode ficar sem uso
    enquanto o pacote do dia está ligado."""
    if cfg is None:
        cfg = carregar(universal)
    if not cfg:
        return
    nomes, sobraram = cfg.get('nomes', {}), set(cfg.get('nomes', {}))
    for dia in djs['dias']:
        # a parada aponta para a atividade por um pedaço do nome: o vínculo é resolvido
        # antes da troca e passa a usar o nome novo inteiro.
        vinculos = []
        for p in (geo.get(dia['data']) or {}).get('paradas', []):
            if p.get('ativ'):
                vinculos.append((p, _atividade(dia, p['ativ'])))
        for a in dia['atividades']:
            sobraram.discard(a['nome'])
            a['nome'] = nomes.get(a['nome'], a['nome'])
        for p, a in vinculos:
            p['ativ'] = a['nome']
        if _novo(cfg, dia['data']):
            g = geo[dia['data']]
            _caminhos(dia['atividades'], g['paradas'], g['pernas'])
    for nome in sorted(sobraram.difference(anteriores)):
        print('otimizacao: nome sem uso: %s' % nome)

    pares, usados = [tuple(p) for p in cfg.get('trocas', [])], set()
    dias = _trocar(djs['dias'], pares, usados)
    djs['dias'][:] = dias
    for k in ('voosNotas', 'voos', 'notas', 'hospedagem'):
        if k in djs:
            djs[k] = _trocar(djs[k], pares, usados)
    for k in list(geo):
        geo[k] = _trocar(geo[k], pares, usados)
    orfas = [de for de, _ in pares if de not in usados]
    # O gerador já conferiu as substituições no programa completo sem parque.
    if orfas and not universal:
        raise SystemExit('otimizacao.json: troca sem uso: "%s"' % orfas[0][:90])

    _textos(djs, geo, cfg)
    _alternativas(geo, cfg)

    for voo in djs.get('voos', []):
        voo['obs'] = cfg.get('voos', {}).get(voo['numero'], voo.get('obs'))
    if cfg.get('voosNotas'):
        djs['voosNotas'] = copy.deepcopy(cfg['voosNotas'])
    djs['notas'] = [n for n in djs.get('notas', []) if n['n'] not in cfg.get('notasFora', [])]
    for nota in djs['notas']:
        nova = cfg.get('notas', {}).get(str(nota['n']))
        if nova and _ligado(cfg, nova.get('pacotes', [])):
            nota['titulo'], nota['texto'] = nova['titulo'], nova['texto']

    if not any(d['total'].get('transportePendente') for d in djs['dias']):
        for linha in djs.get('resumo', []):
            for rotulo, texto in cfg.get('resumo', {}).items():
                if linha['label'].startswith(rotulo):
                    linha['nota'] = texto

    # O valor em reais acompanha o total calculado, em número inteiro: as tarifas são de
    # planejamento e os centavos dariam uma precisão que elas não têm.
    for dia in djs['dias']:
        t = dia['total']
        reais = int(round(((t.get('transp') or 0) + (t.get('ingresso') or 0)) * TAXA_IENE))
        valor = '{:,}'.format(reais).replace(',', '.')
        t['nota'] = ('Parcial: cerca de R$ %s por adulto. Falta a tarifa de um dos trechos.' % valor
                     if t.get('transportePendente') else
                     'Cerca de R$ %s por adulto, entre transporte e ingressos.' % valor)


def _cartoes(geo, fotos, cfg=None, universal=False):
    """A foto de cada cartão que fotos/cartoes.json descreve, por cima da que veio do mapa.

    Cada foto leva também a luz em que foi feita. O checar.js compara com o horário da
    parada: foto de noite em visita de manhã é erro."""
    if not fotos or not os.path.exists(CARTOES):       # a planilha exportada não leva fotos
        return
    cfg = cfg or carregar(universal) or {'dias': {}}
    tab = json.loads(io.open(CARTOES, encoding='utf-8').read())
    outras = tab.get('universal', {})
    if universal:
        outras = {data: tab['cartoes'].pop(data, {}) for data in DIAS_UNIVERSAL}
        tab['cartoes'].update(tab.get('universal', {}))
    baixadas = {nome: fotos.pop(nome, None) for nome in tab['acervo']}
    por_arquivo = {}
    for chave, info in fotos.items():
        por_arquivo.setdefault(info['arq'], []).append(chave)
    for arq, luz in tab['luz'].items():
        if arq not in por_arquivo:
            if universal:
                continue
            raise SystemExit('cartoes.json: a foto %s não é usada em nenhum cartão' % arq)
        for chave in por_arquivo[arq]:
            fotos[chave] = dict(fotos[chave], luz=luz)
    donos = {}
    for data, g in geo.items():
        if 'paradas' in g:
            donos.update(('%s-%s' % (data, p['id']), p) for p in g['paradas'])
            donos.update(('%s-alt%d' % (data, i), x)
                         for i, x in enumerate(g.get('alternativas', [])))
    for arq, foco in tab['foco'].items():
        if arq not in por_arquivo:
            if universal:
                continue
            raise SystemExit('cartoes.json: a foto %s não é usada em nenhum cartão' % arq)
        for chave in set(por_arquivo[arq]) & set(donos):
            donos[chave]['foco'] = foco
    usadas = {nome for dia in outras.values() for nome in dia.values()}
    for data, cartoes in tab['cartoes'].items():
        if _novo(cfg, data) is False:
            continue
        for cid, nome in cartoes.items():
            g, alt = geo[data], re.match(r'alt(\d+)$', cid)
            alvo = (g['alternativas'][int(alt.group(1))] if alt
                    else next((p for p in g['paradas'] if p['id'] == cid), None))
            if alvo is None:
                raise SystemExit('cartoes.json: parada inexistente %s/%s' % (data, cid))
            f = tab['acervo'].get(nome)
            if f is None:
                raise SystemExit('cartoes.json: a foto "%s" não está no acervo' % nome)
            if not baixadas[nome]:
                raise SystemExit('cartoes.json: falta baixar "%s"; rode fotos.py' % nome)
            usadas.add(nome)
            foto = dict(baixadas[nome], luz=f['luz'])
            fotos['%s-%s' % (data, cid)] = foto
            if 'oficial' in f:
                # A casa hospeda o original. O app guarda uma foto de apoio com crédito próprio.
                oficial = f['oficial']
                apoio = {k: foto[k] for k in ('autor', 'pagina', 'lic', 'licurl')}
                apoio['nota'] = f['nota']
                foto.update(apoio=apoio, externa=oficial['src'], autor=oficial['autor'],
                            pagina=oficial['pagina'], lic='', licurl='')
                f = dict(f, nota=oficial['nota'])
            for campo, de in (('foco', 'foco'), ('fotonota', 'nota')):
                alvo.pop(campo, None)
                if f.get(de):
                    alvo[campo] = f[de]
    for nome in sorted(set(tab['acervo']) - usadas):
        print('cartoes.json: foto sem uso: %s' % nome)


def montar(dados, geo, fotos, universal=False):
    """O roteiro pronto para publicar, do extrato da planilha à grafia final.

    O site e a planilha de exportação saem daqui, para os dois terem o mesmo programa.
    """
    import ajustes
    import apresentacao
    djs = ajustes.aplicar(dados)
    anteriores = {a['nome'] for dia in djs['dias'] for a in dia['atividades']}
    # os dias novos entram antes da apresentação, para o texto dela valer também neles
    cfg = carregar(universal)
    aplicar(djs, geo, fotos, cfg)
    djs, geo = apresentacao.preparar(djs), apresentacao.limpar_textos(geo)
    finalizar(djs, geo, anteriores, cfg, universal)
    djs['dias'], geo = apresentacao.grafar(djs['dias']), apresentacao.grafar(geo)
    _cartoes(geo, fotos, cfg, universal)
    return djs, geo
