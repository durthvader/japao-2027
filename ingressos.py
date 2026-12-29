# -*- coding: utf-8 -*-
"""Ingressos e reservas: do ingressos.json para a página, os dias, a home e o .ics.

O ingressos.json é o único lugar onde se edita preço, data de venda ou link. Aqui as
datas saem do horário do Japão para o de Fortaleza, que é onde a compra acontece, e o
gerar_site.py recebe:

  pagina(cfg, titulos)   HTML da lista de ingressos.html
  por_parada(cfg, data)  avisos de compra das paradas de um dia
  proximos(cfg)          prazos para a página inicial
  agenda(cfg)            texto do ingressos.ics, com um lembrete por venda
"""
import datetime as dt
import io, json, os
from html import escape

import otimizacao

BASE = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(BASE, 'ingressos.json')
FORTALEZA = dt.timezone(dt.timedelta(hours=-3))
JAPAO = dt.timezone(dt.timedelta(hours=9))
TAXA_IENE = 0.033
MESES = ['', 'janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
SEMANA = ['segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado', 'domingo']
CONFIANCA = {
    'oficial': 'Data publicada pelo vendedor',
    'regra': 'Data calculada pela regra do vendedor',
    'precedente': 'Data prevista pelo que ocorreu em 2026',
}
CIDADES = {'osaka': 'Osaka', 'kyoto': 'Kyoto', 'fuji': 'Fuji', 'tokyo': 'Tóquio'}


def carregar(geo=None, universal=False):
    cfg = otimizacao.escolher(json.loads(io.open(ARQ, encoding='utf-8').read()), universal=universal)
    for lista in ('noDia', 'gratis'):
        cfg[lista].sort(key=lambda i: i['visita'])
    ids = [i['id'] for i in cfg['itens']]
    if len(set(ids)) != len(ids):
        raise SystemExit('ingressos.json: id repetido')
    for i in cfg['itens']:
        if not i.get('abre') and not i.get('ordem'):
            raise SystemExit('ingressos.json: %s sem data de venda' % i['id'])
        i['_quando'] = dt.datetime.fromisoformat(i.get('abre') or i['ordem'])
        # O valor de oito adultos e dois adolescentes pode incluir uma tarifa extra pelos bebês.
        for tarifa in [i, i.get('alternativa', {})]:
            adulto = tarifa.get('adulto', 0)
            grupo = tarifa.get('grupo', 0) - tarifa.get('bebes', 0)
            if tarifa.get('grupo') and not 8 * adulto <= grupo <= 10 * adulto:
                raise SystemExit('ingressos.json: confira o total do grupo em ' + tarifa['id'])
            if tarifa.get('cada') and adulto and _iene(adulto) not in tarifa['cada']:
                raise SystemExit("ingressos.json: em %s, 'cada' e 'adulto' trazem preços diferentes" % tarifa['id'])
    if geo:
        # uma parada renomeada ou movida deixaria o aviso de compra solto no dia errado
        for i in cfg['itens'] + cfg['noDia']:
            paradas = [p['id'] for p in (geo.get(i['visita']) or {}).get('paradas', [])]
            if i.get('parada') and i['parada'] not in paradas:
                raise SystemExit('ingressos.json: %s aponta para a parada %s, que não existe em %s'
                                 % (i['nome'], i['parada'], i['visita']))
    cfg['itens'].sort(key=lambda i: i['_quando'])
    return cfg


def _hora(d):
    return '%dh%s' % (d.hour, ('%02d' % d.minute) if d.minute else '')


def _dm(iso):
    return '%s/%s' % (iso[8:10], iso[5:7])


def _iene(n):
    return '¥' + '{:,}'.format(int(n)).replace(',', '.')


def _reais(n):
    v = int(round(n * TAXA_IENE / 5.0)) * 5
    return 'R$ ' + '{:,}'.format(v).replace(',', '.')


def _preco(item):
    """Preço por adulto: o texto de 'cada', quando ele varia, ou o valor de 'adulto'."""
    return item.get('cada') or (_iene(item['adulto']) if item.get('adulto') else '')


def quando(item):
    """Textos de data de um item: dia e hora em Fortaleza, mais a referência do Japão."""
    if item.get('abreTexto'):
        return {'curto': item['abreCurto'], 'hora': '', 'longo': item['abreTexto'], 'japao': ''}
    f, j = item['_quando'].astimezone(FORTALEZA), item['_quando'].astimezone(JAPAO)
    longo = '%s, %02d/%02d, às %s em Fortaleza' % (SEMANA[f.weekday()], f.day, f.month, _hora(f))
    if f.hour == 0:
        antes = f - dt.timedelta(days=1)
        longo += ', na virada de %02d para %02d' % (antes.day, f.day)
    return {'curto': '%02d/%02d' % (f.day, f.month), 'hora': _hora(f), 'longo': longo,
            'japao': '%02d/%02d às %s no Japão' % (j.day, j.month, _hora(j))}


def _icone(nome, extra=''):
    return '<svg class="ic%s" aria-hidden="true"><use href="#i-%s"/></svg>' % (extra, nome)


ICONE_TIPO = {'ingresso': 'ingresso', 'data': 'ingresso', 'transporte': 'shinkansen', 'mesa': 'relogio'}


def _visita(item):
    """Dia do uso. Só quem tem hora marcada mostra a hora."""
    return _dm(item['visita']) + ('' if item['tipo'] == 'data' else ' às ' + _hora(
        dt.datetime.fromisoformat('%sT%s' % (item['visita'], item['hora']))))


def _linha(item, dias):
    q = quando(item)
    e = lambda s: escape(str(s), quote=True)
    n = dias.get(item['visita'])
    visita = _visita(item)
    dia_link = ('<a href="dia-%02d.html#c-%s">Ver no roteiro de %s</a>' % (n, e(item['parada']), _dm(item['visita']))
                if n and item.get('parada') else '')
    valor = ''
    if _preco(item):
        valor = '<b>%s</b><small>por adulto%s</small>' % (
            e(_preco(item)), ', ≈ ' + _reais(item['adulto']) if item.get('adulto') else '')
    valor = '<span class="ing-valor">%s</span>' % valor
    data = ' data-aberto' if item.get('aberto') else (
        '' if item.get('abreTexto') else ' data-abre="%s"' % item['_quando'].isoformat())
    icone = 'onibus' if 'nibus' in item['nome'] else ICONE_TIPO[item['tipo']]

    corpo = []
    corpo.append('<p class="ing-comprar">%s</p>' % e(item['comprar']))
    fatos = []
    if item.get('abreTexto'):
        venda = q['longo'] + '.'
    else:
        venda = '%s (%s).' % (q['longo'][0].upper() + q['longo'][1:], q['japao'])
    if item.get('confianca') and not item.get('aberto'):
        venda += ' ' + CONFIANCA[item['confianca']] + '.'
    fatos.append(('Venda', venda))
    if item.get('limiteTexto'):
        fatos.append(('Prazo final', item['limiteTexto']))
    if item.get('aviso'):
        fatos.append(('Atenção', item['aviso']))
    if item.get('precos'):
        fatos.append(('Preço', '<br>'.join('%s: <b>%s</b>' % (e(a), e(b)) for a, b in item['precos'])))
    if item.get('grupo'):
        fatos.append(('Grupo', '%s, %s' % (_iene(item['grupo']), item['grupoNota'])))
    fatos.append(('Se esgotar', item['semVaga']))
    linhas = []
    for rotulo, texto in fatos:
        linhas.append('<div><dt>%s</dt><dd>%s</dd></div>' % (rotulo, texto if rotulo == 'Preço' else e(texto)))
    corpo.append('<dl class="ing-fatos">%s</dl>' % ''.join(linhas))
    if item.get('regras'):
        corpo.append('<ul class="ing-regras">%s</ul>' % ''.join('<li>%s</li>' % e(r) for r in item['regras']))
    links = []
    if item.get('link'):
        links.append('<a class="plink" href="%s" target="_blank" rel="noopener">Abrir %s %s</a>'
                     % (e(item['link']), e(item['linkTexto']), _icone('externo')))
    if item.get('alternativa'):
        links.append('<a class="plink" href="guias.html#sumo">Calcular o preço para os 13</a>')
    if dia_link:
        links.append(dia_link.replace('<a ', '<a class="plink" '))
    corpo.append('<p class="plinks">%s</p>' % ''.join(links))

    return (
        '<li class="ing-item c-%s" id="%s" data-id="%s"%s>'
        '<details class="ing-det" data-print-ignore="true"><summary class="ing-sum">'
        '<span class="ing-data"><b>%s</b>%s</span>'
        '<span class="ing-nome">%s<span><strong>%s</strong>'
        '<small>%s, %s</small><small class="ing-conta" data-conta></small></span></span>'
        '%s</summary><div class="ing-corpo">%s</div></details>'
        '<label class="ing-ok"><input type="checkbox" data-compra="%s"><span>%s<span class="visually-hidden">: %s</span></span></label>'
        '</li>'
        % (e(item['cidade']), e(item['id']), e(item['id']), data,
           e(q['curto']), '<small>%s</small>' % e(q['hora']) if q['hora'] else '', _icone(icone), e(item['nome']),
           e(CIDADES[item['cidade']]), e(visita), valor, ''.join(corpo), e(item['id']),
           'Reservado' if item['tipo'] == 'mesa' else 'Comprado', e(item['nome'])))


def pagina(cfg, dias):
    """HTML das listas de ingressos.html. 'dias' liga a data ao número do dia no roteiro."""
    e = lambda s: escape(str(s), quote=True)
    antes = [i for i in cfg['itens'] if i['obrigatorio']]
    opcionais = [i for i in cfg['itens'] if not i['obrigatorio']]

    abertos = [i for i in antes if i.get('aberto')]
    meses = {}
    for i in antes:
        if i.get('aberto'):
            continue
        f = i['_quando'].astimezone(FORTALEZA)
        meses.setdefault((f.year, f.month), []).append(i)

    partes = []
    if abertos:
        partes.append(_grupo('Já à venda', abertos, dias))
    for (ano, mes), itens in sorted(meses.items()):
        nome = MESES[mes].capitalize() + (' de %d' % ano if mes == 1 else '')
        partes.append(_grupo(nome, itens, dias))

    opc = '<ol class="ing-lista">%s</ol>' % ''.join(_linha(i, dias) for i in opcionais)

    linhas = []
    for r in cfg['noDia']:
        n = dias.get(r['visita'])
        nome = ('<a href="dia-%02d.html#c-%s">%s</a>' % (n, e(r['parada']), e(r['nome']))) if n else e(r['nome'])
        linhas.append(
            '<tr><td class="ing-dia">%s</td><th scope="row">%s%s</th><td data-r="Adulto">%s</td>'
            '<td data-r="Adolescentes">%s</td><td data-r="Entrada até">%s</td></tr>'
            % (_dm(r['visita']), nome,
               ('<small>%s</small>' % e(r['nota'])) if r.get('nota') else '',
               e(r['adulto']), e(r['jovens']), e(r['limite'])))
    tabela = (
        '<div class="tabela-rola"><table class="ing-tabela"><thead><tr><th scope="col">Dia</th><th scope="col">Lugar</th>'
        '<th scope="col">Adulto</th><th scope="col">Adolescentes</th><th scope="col">Entrada até</th></tr></thead>'
        '<tbody>%s</tbody></table></div>' % ''.join(linhas))

    gratis = ''.join('<li><span>%s</span>%s</li>' % (_dm(g['visita']), e(g['nome'])) for g in cfg['gratis'])
    total = sum(i.get('adulto') or 0 for i in antes)
    for item in abertos:
        if not item.get('alternativa'):
            continue
        outra = dict(item, **item['alternativa'])
        delta = outra['adulto'] - item['adulto']
        mes = sum(i.get('adulto') or 0 for i in abertos) + delta
        partes.append('<template data-ing-troca="%s" data-total="%s" data-reais="%s" data-mes="%s por adulto, cerca de %s">%s</template>'
                      % (e(item['id']), _iene(total + delta), _reais(total + delta), _iene(mes), _reais(mes), _linha(outra, dias)))
    return {
        'antes': ''.join(partes),
        'opcionais': opc,
        'noDia': tabela,
        'gratis': '<ul class="ing-gratis">%s</ul>' % gratis,
        'nAntes': len(antes),
        'total': _iene(total),
        'totalReais': _reais(total),
        'conferido': '%s/%s/%s' % (cfg['conferidoEm'][8:10], cfg['conferidoEm'][5:7], cfg['conferidoEm'][:4]),
    }


def _grupo(nome, itens, dias):
    soma = sum(i.get('adulto') or 0 for i in itens)
    return (
        '<section class="ing-mes"><header><h3>%s</h3><p>%s por adulto, cerca de %s</p></header>'
        '<ol class="ing-lista">%s</ol></section>'
        % (escape(nome), _iene(soma), _reais(soma), ''.join(_linha(i, dias) for i in itens)))


def por_parada(cfg, data):
    """O que a página do dia mostra em cada parada: comprar antes ou pagar na hora."""
    saida = {}
    for i in cfg['itens']:
        if i['visita'] != data or not i.get('parada'):
            continue
        q = quando(i)
        saida.setdefault(i['parada'], []).append({
            'id': i['id'], 'nome': i['nome'], 'hora': i['hora'], 'tipo': i['tipo'],
            'antes': bool(i['obrigatorio']), 'aberto': bool(i.get('aberto')),
            'quando': q['longo'] if not q['japao'] else q['longo'] + ' (' + q['japao'] + ')',
            'curto': (q['curto'] + (' às ' + q['hora'] if q['hora'] else '')),
            'prazo': i.get('prazoDia') or '',
            **({'alternativa': {k: i['alternativa'][k] for k in ('id', 'nome', 'hora', 'abreTexto', 'link', 'adulto')}}
               if i.get('alternativa') else {}),
        })
    return saida


def proximos(cfg):
    """Prazos em ordem, para a página inicial. O navegador esconde os que já passaram."""
    saida = []
    for i in cfg['itens']:
        if not i['obrigatorio']:
            continue
        q = quando(i)
        saida.append({
            'id': i['id'], 'nome': i['nome'], 'cidade': i['cidade'],
            'visita': _visita(i),
            'curto': q['curto'], 'hora': q['hora'],
            'quando': i['_quando'].isoformat(), 'aberto': bool(i.get('aberto')),
            'aprox': bool(i.get('abreTexto')),
        })
    return saida


def agenda(cfg):
    """Arquivo de calendário com um lembrete por abertura de venda."""
    def esc(s):
        return str(s).replace('\\', '\\\\').replace(';', '\\;').replace(',', '\\,').replace('\n', '\\n')

    def dobrar(linha):
        # o formato limita cada linha a 75 bytes; a continuação começa com espaço
        saida, atual = [], ''
        for c in linha:
            if len((atual + c).encode('utf-8')) > 73:
                # Evita um espaço no fim da linha sem perder a separação das palavras.
                corte = atual.rstrip(' ')
                saida.append(corte)
                atual = ' ' + atual[len(corte):]
            atual += c
        return '\r\n'.join(saida + [atual])

    carimbo = cfg['conferidoEm'].replace('-', '') + 'T000000Z'
    linhas = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//Japao 2027//Ingressos//PT-BR',
              'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:Japão 2027: vendas']
    for i in cfg['itens']:
        if i.get('aberto'):
            continue
        ini = i['_quando'].astimezone(dt.timezone.utc)
        titulo = ('Consultar venda: ' if i.get('abreTexto') else 'Abre a venda: ') + i['nome']
        q = quando(i)
        texto = '%s\n%s' % (q['longo'][0].upper() + q['longo'][1:] + (' (%s).' % q['japao'] if q['japao'] else '.'),
                            i['comprar'])
        if i.get('adulto'):
            texto += '\nPreço: %s por adulto.' % _preco(i)
        if i.get('link'):
            texto += '\n' + i['link']
        linhas += ['BEGIN:VEVENT', 'UID:%s@japao-2027' % i['id'], 'DTSTAMP:' + carimbo,
                   'DTSTART:' + ini.strftime('%Y%m%dT%H%M%SZ'),
                   'DTEND:' + (ini + dt.timedelta(minutes=30)).strftime('%Y%m%dT%H%M%SZ'),
                   'SUMMARY:' + esc(titulo), 'DESCRIPTION:' + esc(texto)]
        if i.get('link'):
            linhas.append('URL:' + i['link'])
        for antes in ('-P1D', '-PT30M'):
            linhas += ['BEGIN:VALARM', 'ACTION:DISPLAY', 'DESCRIPTION:' + esc(titulo),
                       'TRIGGER:' + antes, 'END:VALARM']
        linhas.append('END:VEVENT')
    linhas.append('END:VCALENDAR')
    return '\r\n'.join(dobrar(l) for l in linhas) + '\r\n'
