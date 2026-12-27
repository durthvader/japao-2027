# -*- coding: utf-8 -*-
"""Como se chega a cada parada de um dia: os trechos do mapa em uma frase.

Serve à planilha (exportar_xlsx.py) e ao mapa da viagem (gerar_site.py), para os dois
dizerem o mesmo caminho.
"""
import re


def listadas(g):
    """As paradas do dia sem as estações de passagem, na ordem do percurso."""
    lista = [p for p in g['paradas'] if p.get('ativ') or p['tipo'] != 'estacao']
    if not lista[0].get('ativ') and lista[1].get('hora') == lista[0].get('hora'):
        lista = lista[1:]           # o check-out já é a saída do hotel
    return lista


def estacao(nome):
    """'Estação Asakusa (Toei Asakusa)' vira 'Asakusa': a linha vem escrita ao lado."""
    return re.sub(r'^(Estação|Parada)( de)? ', '', re.split(r' \(|, | / ', nome)[0])


def trajetos(g, listadas):
    """Trechos que chegam a cada parada da lista.

    Uma parada com "sai" é o embarque de um trem ou ônibus: o que parte dali, até a
    estação indicada, conta para ela. É a regra de otimizacao._distribuir_pernas, com as
    refeições na lista: lá, o trecho até o restaurante entra na atividade seguinte.
    """
    por_id = {p['id']: p for p in g['paradas']}
    donos, monte, embarque, ate = {i: [] for i in listadas}, [], None, None
    for t in g['pernas']:
        if t['de'] in donos:
            ate = por_id[t['de']].get('sai')
            embarque = t['de'] if ate else None
        (donos[embarque] if embarque else monte).append(t)
        if t['para'] == ate:
            embarque = ate = None
        if t['para'] in donos:
            donos[t['para']] += monte
            monte = []
    if monte:
        raise SystemExit('trecho sem parada de chegada: %s' % monte)
    return donos


def caminho(trechos, por_id, donos):
    """'3 min a pé, Sakaisuji até Dobutsuen-mae (2 min) e 14 min a pé'."""
    passos = []
    for t in trechos:
        tempo = t.get('min') or 0
        if t['modo'] == 'pe':
            if passos and isinstance(passos[-1], int):
                passos[-1] += tempo
            else:
                passos.append(tempo)
            continue
        ate = '' if t['para'] in donos else ' até ' + estacao(por_id[t['para']]['nome'])
        linha = t.get('linha') or {'metro': 'metrô', 'onibus': 'ônibus'}.get(t['modo'], t['modo'])
        linha = re.sub('^(Ônibus|Metrô|Traslado)', lambda m: m.group().lower(), linha)
        passos.append(linha + ate + (' (%d min)' % tempo if tempo else ''))
    passos = ['%d min a pé' % x if isinstance(x, int) else x for x in passos if x]
    if not passos:
        return 'no mesmo prédio' if trechos else ''
    frase = ' e '.join([', '.join(passos[:-1])] * (len(passos) > 1) + passos[-1:])
    return frase[0].upper() + frase[1:]
