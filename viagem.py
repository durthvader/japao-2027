# -*- coding: utf-8 -*-
"""Dados do mapa da viagem (mapa.html): as cidades, os 18 dias, as paradas e os trechos.

O número de cada parada é o mesmo da página do dia: passeio e refeição do programa recebem
número; hotel, trem, voo e mala recebem ícone, e a refeição fora do programa, um garfo.
"""
import re

import paginas
from trajetos import caminho, estacao, listadas, trajetos

SEM_NUMERO = {'base', 'hospedagem', 'evento', 'estacao'}

# Estações do Tokaido, de Tóquio a Osaka. O trem-bala desce pela costa: uma reta entre
# Tóquio e Osaka atravessaria os Alpes japoneses no mapa.
TOKAIDO = [(35.6812, 139.7671), (35.5069, 139.6171), (35.2564, 139.1554), (35.1264, 138.9110),
           (34.9716, 138.3890), (34.7038, 137.7349), (34.7629, 137.3817), (35.1709, 136.8816),
           (35.3157, 136.6857), (35.3144, 136.2902), (34.9858, 135.7588), (34.7335, 135.5002)]


def cidade_do_ponto(lat, lng):
    """Onde a parada fica. Num dia de viagem ela pode estar fora da cidade em que o grupo dorme."""
    if lng > 139.2:
        return 'tokyo'
    if lng > 138.3:
        return 'fuji'
    return 'kyoto' if lat > 34.9 else 'osaka'


def limpo(d):
    """Sem os campos vazios, que a página trata como ausentes."""
    return {k: v for k, v in d.items() if v not in (None, '', '—', [], 0)}


def icone(p, nome):
    k = nome.lower()
    if p.get('ai') is None and p['tipo'] != 'base':
        return 'comida' if p['tipo'] == 'comida' else 'pino'
    if re.search(r'\bvoo\b', k):
        return 'aviao'
    if re.match(r'malas|retirada', k):
        return 'mala'
    if p['tipo'] in ('base', 'hospedagem') or 'check-' in k:
        return 'casa'
    if 'shinkansen' in k:
        return 'shinkansen'
    return 'onibus' if 'ônibus' in k else 'trem'


def foto(fpar, chave, p):
    f = fpar.get(chave)
    if not f:
        return None
    return limpo({'arq': f['arq'], 'autor': f['autor'], 'lic': f['lic'], 'licurl': f['licurl'],
                  'pagina': f['pagina'], 'foco': p.get('foco'), 'nota': p.get('fotonota')})


def foto_da_alternativa(fpar, data, i, x, por_id):
    """A foto própria ou, na falta dela, a da primeira parada citada, como na página do dia."""
    propria = foto(fpar, '%s-alt%d' % (data, i), x)
    if propria:
        return propria
    citada = next((r for r in x.get('refs') or [] if '%s-%s' % (data, r) in fpar), None)
    return foto(fpar, '%s-%s' % (data, citada), por_id[citada]) if citada else None


def costa(de, para):
    """As estações do Tokaido entre as duas pontas de um trecho de trem-bala."""
    def perto(p):
        return min(range(len(TOKAIDO)), key=lambda i: (TOKAIDO[i][0] - p['lat']) ** 2 + (TOKAIDO[i][1] - p['lng']) ** 2)
    a, b = perto(de), perto(para)
    meio = TOKAIDO[a + 1:b] if a < b else TOKAIDO[b + 1:a][::-1]
    return [list(x) for x in meio]


def dia(n, d, g, etapa, fpar):
    t, por_id = d['total'], {p['id']: p for p in g['paradas']}
    lista = listadas(g)
    donos = trajetos(g, [p['id'] for p in lista])
    numero, paradas = 0, []
    for p in lista:
        a = d['atividades'][p['ai']] if p.get('ai') is not None else {}
        nome = a.get('nome') or p['nome']
        conta = bool(a) and p['tipo'] not in SEM_NUMERO
        numero += conta
        hotel = p['id'] in ('base', 'fim') and not a
        paradas.append(limpo({
            'id': p['id'], 'n': numero if conta else None, 'ic': None if conta else icone(p, nome),
            'nome': nome, 'tipo': p['tipo'], 'lat': p['lat'], 'lng': p['lng'],
            'cidade': cidade_do_ponto(p['lat'], p['lng']),
            'hora': paginas.hora(p.get('hora')), 'fim': paginas.hora(p.get('fim')),
            'como': caminho(donos[p['id']], por_id, donos),
            'area': a.get('area'), 'bebe': a.get('bebe'), 'func': a.get('horario'), 'custo': a.get('ingresso'),
            'gm': p.get('gmaps') or nome,
            'ponta': ('Saída' if p['id'] == 'base' else 'Chegada') if hotel else None,
            'foto': foto(fpar, '%s-%s' % (d['data'], p['id']), p)}))
    fatos = ['%s km' % paginas.km(t['km']), '%s em trajetos' % paginas.duracao(t['min'])]
    if t.get('km_pe'):
        fatos.append('%s km a pé' % paginas.km(t['km_pe']))
    gasto = (t.get('transp') or 0) + (t.get('ingresso') or 0)
    if gasto:
        fatos.append('%s por adulto' % paginas.iene(gasto))
    visitas = [p['cidade'] for p in paradas if p['tipo'] not in SEM_NUMERO]
    return {
        'n': n, 'data': d['data'], 'semana': d['semana'], 'titulo': g['titulo'], 'url': 'dia-%02d.html' % n,
        'fatos': ', '.join(fatos), 'pe': '%s km' % paginas.km(t['km_pe']) if t.get('km_pe') else '', 'cidade': etapa['cidade'], 'noite': d['cidade'],
        'cidades': sorted(set(visitas), key=visitas.index),
        'paradas': paradas,
        'estacoes': [[p['id'], estacao(p['nome']), p['lat'], p['lng']] for p in g['paradas'] if p not in lista],
        # de, para, a pé, cor da linha, estações do caminho
        'pernas': [[x['de'], x['para'], int(x['modo'] == 'pe'), x.get('cor') or '',
                    costa(por_id[x['de']], por_id[x['para']]) if 'Shinkansen' in (x.get('linha') or '') else []]
                   for x in g['pernas']],
        'alternativas': [limpo({
            'i': i, 'tipo': x['tipo'], 'titulo': x['titulo'], 'texto': x['texto'], 'nome': x['ponto']['nome'],
            'lat': x['ponto']['lat'], 'lng': x['ponto']['lng'], 'gm': x['ponto'].get('gmaps') or x['ponto']['nome'],
            'cidade': cidade_do_ponto(x['ponto']['lat'], x['ponto']['lng']),
            'foto': foto_da_alternativa(fpar, d['data'], i, x, por_id)})
            for i, x in enumerate(g.get('alternativas') or []) if x.get('ponto')],
    }


def dados(djs, geo, fpar, etapas):
    """O que o script do mapa lê: etapas com a hospedagem e os dias completos."""
    def da_data(data):
        return next(e for e in etapas if e['inicio'] <= data <= e['fim'])
    trocas = {e['inicio'] for e in etapas} | {djs['dias'][-1]['data']}
    dias = [dia(n, d, geo[d['data']], da_data(d['data']), fpar) for n, d in enumerate(djs['dias'], 1)]
    for d in dias:
        if d['noite'] != d['cidade'] or d['data'] in trocas:
            d['viagem'] = 1         # dia em que o grupo troca de cidade, chega ou volta
    bases, cidades = geo['_bases'], {}
    for e in etapas:
        cidades.setdefault(e['cidade'], {'id': e['cidade'], 'slug': e['slug'], 'nome': e['hospedagem']['cidadeNome']})
    return {
        'cidades': list(cidades.values()),
        'etapas': [{'cidade': e['cidade'], 'nome': e['nome'], 'inicio': e['inicio'], 'fim': e['fim'], 'resumo': e['resumo'],
                    'noites': e['resumo'].rsplit(' no ', 1)[0],
                    'hotel': limpo({'nome': bases[e['id']]['nome'], 'endereco': bases[e['id']].get('endereco'),
                                    'gm': bases[e['id']]['gmaps'], 'lat': bases[e['id']]['lat'], 'lng': bases[e['id']]['lng']})}
                   for e in etapas],
        'dias': dias}
