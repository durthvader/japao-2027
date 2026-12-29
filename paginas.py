# -*- coding: utf-8 -*-
"""Blocos em HTML das páginas gerais: home, roteiro, logística, preparação e guias.

O texto vem do paginas.json e os números vêm dos dias, para uma página não discordar da
outra. O template.html marca cada bloco com {{nome}}; blocos() devolve um dicionário com
todos eles e o gerar_site.py para se sobrar ou faltar algum.
"""
import io, json, os, re
from html import escape

import ingressos as ing
import otimizacao

BASE = os.path.dirname(os.path.abspath(__file__))
ARQ = os.path.join(BASE, 'paginas.json')
SEMANA_CURTA = {'segunda': 'seg', 'terça': 'ter', 'quarta': 'qua', 'quinta': 'qui',
                'sexta': 'sex', 'sábado': 'sáb', 'domingo': 'dom'}
KANJI = {'osaka': '大阪', 'kyoto': '京都', 'fuji': '富士', 'tokyo': '東京'}
EXTENSO = ['', 'uma', 'duas', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez',
           'onze', 'doze', 'treze', 'catorze', 'quinze', 'dezesseis']
CIDADES = {'osaka': 'Osaka', 'kyoto': 'Kyoto', 'fuji': 'Kawaguchiko', 'tokyo': 'Tóquio'}
# paradas que contam como passeio na lista do roteiro; o resto é deslocamento e apoio
PASSEIO = {'comida', 'compras', 'espetaculo', 'mirante', 'monumento', 'museu', 'parque',
           'passeio', 'templo', 'vista'}


def e(s):
    return escape(str('' if s is None else s), quote=True)


def ic(nome):
    return '<svg class="ic" aria-hidden="true"><use href="#i-%s"/></svg>' % nome


def dm(iso):
    return '%s/%s' % (iso[8:10], iso[5:7])


def num(n, casas=0):
    s = ('{:,.%df}' % casas).format(n)
    return s.replace(',', '_').replace('.', ',').replace('_', '.')


def iene(n):
    return '¥' + num(n)


def reais(n, casas=0):
    return 'R$ ' + num(n, casas)


def hora(texto):
    """'08:15' vira '8h15'. Uma parada sem hora marcada traz texto, como 'Até 10:00'."""
    return re.sub(r'\b(\d{1,2}):(\d{2})\b', lambda m: '%dh%s' % (
        int(m.group(1)), '' if m.group(2) == '00' else m.group(2)), texto or '')


def duracao(minutos):
    h, m = divmod(int(round(minutos)), 60)
    return '%d min' % m if not h else ('%dh' % h if not m else '%dh%02d' % (h, m))


def link_externo(url, texto):
    return ('<a class="plink" href="%s" target="_blank" rel="noopener">%s %s</a>'
            % (e(url), e(texto), ic('externo')))


def link(url, texto, classe='link-simples'):
    if url.startswith('http'):
        return ('<a class="%s" href="%s" target="_blank" rel="noopener">%s %s</a>'
                % (classe, e(url), e(texto), ic('externo')))
    return '<a class="%s" href="%s">%s %s</a>' % (classe, e(url), e(texto), ic('seta'))


class Contexto:
    """Dias, mapa e fotos já processados, com as buscas que os blocos repetem."""

    def __init__(self, djs, geo, fpar, creditos, etapas, compras, universal=False):
        self.djs, self.geo, self.fpar = djs, geo, fpar
        self.creditos, self.etapas, self.compras = creditos, etapas, compras
        self.cfg = otimizacao.escolher(json.loads(io.open(ARQ, encoding='utf-8').read()), universal=universal)
        self.dias = djs['dias']
        self.num = {d['data']: n for n, d in enumerate(self.dias, 1)}
        self.usadas = []

    def parada(self, data, pid):
        for p in self.geo.get(data, {}).get('paradas', []):
            if p['id'] == pid:
                return p
        raise SystemExit('paginas.json: a parada %s não existe em %s' % (pid, data))

    def url_parada(self, data, pid):
        self.parada(data, pid)
        return 'dia-%02d.html#c-%s' % (self.num[data], pid)

    def capa(self, data):
        chave = self.cfg['capas'][data]
        return self.foto(chave if chave in self.creditos else (data, chave))

    def capa_etapa(self, etapa):
        chave = self.cfg['capasEtapas'][etapa]
        return self.foto(chave if chave in self.creditos else tuple(chave.split('/')))

    def foto(self, chave):
        """Foto de cidade ('kyoto') ou de parada (data, id): caminho e crédito."""
        if isinstance(chave, tuple):
            info = self.fpar.get('%s-%s' % chave)
            if not info:
                raise SystemExit('sem foto para a parada %s de %s' % (chave[1], chave[0]))
            p = self.parada(*chave)
            legenda = curto(p.get('ativ') or p.get('nome') or '')
            f = dict(info, arquivo='fotos/' + info['arq'], legenda=legenda)
        else:
            info = self.creditos[chave]
            f = dict(info, arquivo='fotos/%s-sm.webp' % chave)
        self.usadas.append(f)
        return f


def curto(nome):
    """Nome da parada sem o complemento: 'Shitennoji, templo de 593' vira 'Shitennoji'."""
    return re.split(r', |: | \(', nome)[0].strip()


COMUNS = ('Almoço', 'Aquário', 'Café', 'Canal', 'Compras', 'Gramado', 'Jantar', 'Jardim', 'Noite', 'Onsen', 'Parque', 'Passeio',
          'Portão', 'Sumô', 'Ônibus')


def enumerar(nomes):
    """'A, almoço em B, jantar em C': depois da vírgula, nome comum fica em minúscula."""
    return ', '.join(minuscula(n) if i else n for i, n in enumerate(nomes))


def minuscula(nome):
    return nome[0].lower() + nome[1:] if nome.startswith(COMUNS) else nome


def km(n):
    """Quilômetros com uma casa, ou sem casa quando o valor é redondo."""
    return num(n, 0 if abs(n - round(n)) < .05 else 1)


# ------------------------------------------------------------------ home
def prazos(ctx):
    linhas = []
    for p in ing.proximos(ctx.compras):
        fixo = '' if p['aprox'] or p['aberto'] else ' data-abre="%s"' % p['quando']
        conta = 'já à venda' if p['aberto'] else 'consulte o site' if p['aprox'] else ''
        linhas.append(
            '<li class="c-%s" data-id="%s"%s><a href="ingressos.html#%s">'
            '<span class="prazo-data"><b>%s</b>%s</span>'
            '<span class="prazo-nome"><strong>%s</strong><small>%s, %s</small></span>'
            '<span class="prazo-conta" data-conta>%s</span>%s</a></li>'
            % (p['cidade'], e(p['id']), fixo, e(p['id']), e(p['curto']),
               '<small>%s</small>' % e(p['hora']) if p['hora'] else '',
               e(p['nome']), CIDADES[p['cidade']], e(p['visita']), conta, ic('seta')))
    return '<ol class="prazos" id="listaPrazos">%s</ol>' % ''.join(linhas)


def etapas_home(ctx):
    partes = []
    for et in ctx.etapas:
        dias = [d for d in ctx.dias if et['inicio'] <= d['data'] <= et['fim']]
        f = ctx.capa_etapa(et['id'])
        lista = ''.join(
            '<li><a href="dia-%02d.html"><time datetime="%s">%s</time><span>%s</span></a></li>'
            % (ctx.num[d['data']], d['data'], dm(d['data']), e(ctx.geo[d['data']]['titulo']))
            for d in dias)
        partes.append(
            '<section class="etapa c-%s" data-inicio="%s" data-fim="%s">'
            '<a class="etapa-foto" href="roteiro.html#etapa-%s" tabindex="-1" aria-hidden="true">'
            '<img src="%s" alt="" loading="lazy" width="720" height="480"><span lang="ja">%s</span></a>'
            '<div class="etapa-txt"><h3><a href="roteiro.html#etapa-%s">%s</a></h3>'
            '<p class="etapa-onde">%s</p><ol class="etapa-dias">%s</ol></div></section>'
            % (et['cidade'], et['inicio'], et['fim'], et['id'], f['arquivo'], KANJI[et['cidade']],
               et['id'], e(et['nome']), e(et['resumo']), lista))
    return ''.join(partes)


def resumo_valor(ctx, inicio):
    for r in ctx.djs['resumo']:
        if r['label'].lower().startswith(inicio):
            return r['valor']
    raise SystemExit('resumo sem a linha "%s"' % inicio)


def custos(ctx):
    transporte = resumo_valor(ctx, 'transporte no japão')
    entradas = resumo_valor(ctx, 'ingressos e atrações')
    comida = 6000 * len(ctx.dias)
    linhas = [
        ('Transporte no Japão', 'Trens-bala com assento reservado, metrô e ônibus', transporte),
        ('Ingressos', 'Compras antecipadas e entradas pagas no dia', entradas),
        ('Alimentação', '¥6.000 por dia, em %d dias' % len(ctx.dias), comida),
    ]
    corpo = ''.join(
        '<tr><th scope="row">%s<small>%s</small></th><td>%s</td><td>%s</td></tr>'
        % (e(a), e(b), iene(v), reais(v * ing.TAXA_IENE)) for a, b, v in linhas)
    total = transporte + entradas + comida
    return (
        '<table class="contas"><thead><tr><th scope="col">Por adulto</th><th scope="col">Ienes</th>'
        '<th scope="col">Reais</th></tr></thead><tbody>%s</tbody><tfoot><tr><th scope="row">Total</th>'
        '<td>%s</td><td>%s</td></tr></tfoot></table>'
        % (corpo, iene(total), reais(total * ing.TAXA_IENE)))


def pendencias(ctx):
    """As tarefas do primeiro grupo do checklist, para a home não repetir o texto."""
    grupo = ctx.cfg['preparacao']['antes'][0]
    return '<ul class="pendencias" id="listaPendencias">%s</ul>' % ''.join(
        '<li data-tarefa="%s"><a href="%s">%s %s</a></li>'
        % (i['id'], i['link'] if i['id'] == 'prep-seul' else 'preparacao.html#' + i['id'],
           e(i['nome']), ic('seta')) for i in grupo['itens'])


# ------------------------------------------------------------------ roteiro
def cartoes(ctx):
    partes, abas = [], ['<button type="button" class="destination-tab" data-etapa="todas" '
                        'aria-pressed="true">Todos</button>']
    for et in ctx.etapas:
        abas.append('<button type="button" class="destination-tab" data-etapa="%s" aria-pressed="false">%s</button>'
                    % (et['id'], e(et['nome'])))
        itens = ''.join(cartao(ctx, d) for d in ctx.dias if et['inicio'] <= d['data'] <= et['fim'])
        partes.append(
            '<section class="stage-group c-%s" data-etapa="%s" aria-labelledby="etapa-%s">'
            '<div class="stage-head"><h2 id="etapa-%s">%s</h2><p>%s</p>'
            '<a class="link-simples" href="mapa.html#%s">Ver no mapa</a></div>'
            '%s<ol class="day-list">%s</ol></section>'
            % (et['cidade'], et['id'], et['id'], et['id'], e(et['nome']), e(et['resumo']), et['slug'],
               '<div id="plano-osaka" data-plano-osaka></div>' if et['id'] == 'osaka_final' else '', itens))
    return ''.join(abas), ''.join(partes)


def cartao(ctx, d):
    n, g = ctx.num[d['data']], ctx.geo[d['data']]
    f = ctx.capa(d['data'])
    ps = g['paradas']
    # paradas sem hora marcada trazem "Livre", "Manhã" ou nada
    horas = [h for p in ps for h in (p.get('hora'), p.get('fim')) if re.fullmatch(r'\d{1,2}:\d{2}', h or '')]
    fatos = ['%s às %s' % (hora(horas[0]), hora(horas[-1]))]
    if d['total'].get('km_pe'):
        fatos.append('%s km a pé' % km(d['total']['km_pe']))
    lugares = []
    for p in ps:
        if p['tipo'] in PASSEIO and (p.get('ativ') or '%s-%s' % (d['data'], p['id']) in ctx.fpar):
            nome = curto(p.get('ativ') or p.get('nome') or '')
            if nome not in lugares:
                lugares.append(nome)
    comprar = [i for i in ctx.compras['itens'] if i['visita'] == d['data'] and i['obrigatorio']]
    aviso = ''
    if comprar:
        aviso = ('<p class="day-compra">%s<span>Comprar antes: %s</span></p>'
                 % (ic('ingresso'), ', '.join('<span data-item="%s">%s</span>' % (i['id'], e(minuscula(i['nome']))) for i in comprar)))
    return (
        '<li class="day-card c-%s" id="dia%d" data-data="%s"><a class="day-card-main" href="dia-%02d.html">'
        '<time class="day-date" datetime="%s"><b>%s</b><span>%s</span></time>'
        '<div class="day-card-copy"><h3>%s</h3><p>%s</p><p class="day-fatos">%s</p>%s</div>'
        '<span class="day-foto"><img src="%s" alt="" loading="lazy"></span></a></li>'
        % (d['cidade'], n, d['data'], n, d['data'], d['data'][8:10], SEMANA_CURTA[d['semana']],
           e(g['titulo']), e(enumerar(lugares)), ' · '.join(fatos), aviso, f['arquivo']))


def chuva(ctx):
    return '<dl class="pares">%s</dl>' % ''.join(
        '<div class="c-%s"><dt>%s</dt><dd>%s</dd></div>' % (i['cidade'], e(i['nome']), e(i['texto']))
        for i in ctx.cfg['chuva'])


def notas(ctx):
    return ''.join('<section><h3>%s</h3><p>%s</p></section>' % (e(n['titulo']), e(n['texto']))
                   for n in ctx.djs['notas'])


# ------------------------------------------------------------------ logística
AEROPORTOS = [(r'fortaleza', 'FOR', 'Fortaleza'), (r'guarulhos', 'GRU', 'Guarulhos'),
              (r'doha', 'DOH', 'Doha'), (r'osaka|kansai', 'KIX', 'Osaka, Kansai')]


def _aero(s):
    for padrao, sigla, nome in AEROPORTOS:
        if re.search(padrao, s, re.I):
            return sigla, nome
    raise SystemExit('aeroporto desconhecido: ' + s)


def horas_texto(s):
    """'02:10' e '01h05' viram '2h10' e '1h05'."""
    s = hora(s)
    return re.sub(r'\b0(\d)h', r'\1h', s)


def voos(ctx):
    metade = [ctx.djs['voos'][:3], ctx.djs['voos'][3:]]
    colunas = []
    for titulo, grupo in zip(('Ida, 13 a 15/03', 'Volta, 1º e 2/04'), metade):
        itens = []
        for k, v in enumerate(grupo):
            so, no = _aero(v['origem'])
            sd, nd = _aero(v['destino'])
            outro_dia = '' if v['saidaData'] == v['chegadaData'] else ' <small>%s</small>' % dm(v['chegadaData'])
            itens.append(
                '<li class="voo"><p class="voo-dia">%s <span>%s, %s</span></p>'
                '<p class="voo-linha"><span><b>%s</b> <abbr title="%s">%s</abbr></span>%s'
                '<span><b>%s</b>%s <abbr title="%s">%s</abbr></span><small>%s</small></p>'
                '<p class="voo-obs">%s</p></li>'
                % (dm(v['saidaData']), e(v['numero']), e(v['operadora'].replace(' · ', ', ')),
                   hora(v['saidaHora']), no, so, ic('seta'), hora(v['chegadaHora']), outro_dia, nd, sd,
                   e(v['duracao'].replace('h00', 'h')), e(horas_texto(v['obs']))))
            if k < len(grupo) - 1:
                itens.append('<li class="voo-espera">%s%s</li>' % (ic('relogio'), e(v['conexao'])))
        colunas.append('<section><h3>%s</h3><ol class="voos">%s</ol></section>' % (titulo, ''.join(itens)))
    return ''.join(colunas)


def voos_notas(ctx):
    return '<dl class="pares">%s</dl>' % ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (e(n['titulo']), e(horas_texto(n['texto'])))
        for n in ctx.djs['voosNotas'] if n.get('texto'))


def somar(ctx, t):
    """Soma as pernas do dia entre duas paradas: minutos em movimento, km e tarifa."""
    ligado, minutos, km, custo, chegou = False, 0, 0, 0, False
    for l in ctx.geo[t['data']]['pernas']:
        if l['de'] == t['de']:
            ligado = True
        if ligado:
            minutos += l.get('min') or 0
            km += l.get('km') or 0
            custo += l.get('custo') or 0
            if l['para'] == t['ate']:
                chegou = True
                break
    if not chegou:
        raise SystemExit('paginas.json: trecho %s sem caminho de %s a %s' % (t['data'], t['de'], t['ate']))
    return minutos, km, custo


def trechos(ctx):
    nomes = {i['id']: i for i in ctx.compras['itens']}
    itens = []
    for t in ctx.cfg['trechos']:
        minutos, km, custo = somar(ctx, t)
        n = ctx.num[t['data']]
        ligacoes = ['<a class="link-simples" href="dia-%02d.html">Passo a passo %s</a>' % (n, ic('seta'))]
        for c in t.get('compras', []):
            ligacoes.append('<a class="link-simples" href="ingressos.html#%s">Comprar: %s %s</a>'
                            % (c, e(nomes[c]['nome']), ic('ingresso')))
        itens.append(
            '<li class="c-%s"><p class="trecho-dia"><b>%s</b><span>%s às %s</span></p><div>'
            '<h3>%s</h3><p>%s</p><p class="trecho-fatos">%s em movimento, %s km, <b>%s</b> por adulto</p>'
            '<p class="trecho-links">%s</p></div></li>'
            % (ctx.dias[n - 1]['cidade'], dm(t['data']), hora(t['sai']), hora(t['chega']),
               e(t['nome']).replace(' → ', ' <span class="seta">%s</span> ' % ic('seta')), e(t['texto']), duracao(minutos),
               num(km, 0), iene(custo), ''.join(ligacoes)))
    return '<ol class="trechos">%s</ol>' % ''.join(itens)


def percurso(ctx):
    """Os mesmos deslocamentos em uma linha cada, ao lado do desenho da rota no mapa."""
    itens = []
    for t in ctx.cfg['trechos']:
        minutos, dist, custo = somar(ctx, t)
        n = ctx.num[t['data']]
        itens.append(
            '<li class="c-%s"><a href="dia-%02d.html"><span class="prazo-data"><b>%s</b><small>%s</small></span>'
            '<span class="prazo-nome"><strong>%s</strong><small>%s km, %s por adulto</small></span>'
            '<span class="prazo-conta">%s</span>%s</a></li>'
            % (ctx.dias[n - 1]['cidade'], n, dm(t['data']), hora(t['sai']),
               e(t['nome']).replace(' → ', ' <span class="seta">%s</span> ' % ic('seta')),
               num(dist, 0), iene(custo), duracao(minutos), ic('seta')))
    return '<ol class="prazos percurso">%s</ol>' % ''.join(itens)


def linha_datas(itens):
    return '<ol class="linha-datas">%s</ol>' % ''.join(
        '<li><b>%s</b><div><strong>%s</strong><p>%s</p></div></li>' % (e(a), e(b), e(c)) for a, b, c in itens)


def malas(ctx):
    plano = linha_datas(ctx.cfg['malas'])
    tabela = ''.join(
        '<tr><th scope="row">Até %s cm</th><td>%s</td><td>%s</td><td>%s</td></tr>' % tuple(e(x) for x in l)
        for l in ctx.cfg['envios'])
    return plano, (
        '<div class="tabela-rola"><table class="tabela"><thead><tr><th scope="col">Soma das três medidas</th>'
        '<th scope="col">Peso máximo</th><th scope="col">Kyoto a Tóquio</th><th scope="col">Tóquio ao KIX</th></tr></thead>'
        '<tbody>%s</tbody></table></div>' % tabela)


def hospedagens(ctx):
    ativas = [h for h in ctx.djs['hospedagem']['a'] if not h.get('cancelada')]
    if len(ativas) != len(ctx.etapas):
        raise SystemExit('hospedagens ativas e etapas não batem')
    extra = {h['etapa']: h for h in ctx.cfg['hospedagens']}
    abas = ['<button type="button" class="destination-tab" data-etapa="todas" aria-pressed="true">Todas</button>']
    itens = []
    for et, h in zip(ctx.etapas, ativas):
        abas.append('<button type="button" class="destination-tab" data-etapa="%s" aria-pressed="false">%s</button>'
                    % (et['id'], e(et['nome'])))
        b, x = et['hospedagem'], extra[et['id']]
        mapa = b['gmaps'] if b['gmaps'].startswith('http') else (
            'https://www.google.com/maps/search/?api=1&query=' + b['gmaps'].replace(' ', '+').replace(',', '%2C'))
        ligacoes = [link_externo(mapa, 'Ver no mapa')]
        if h.get('link') and 'maps' not in h['link']:
            ligacoes.append(link_externo(limpar_url(h['link']), 'Página da hospedagem'))
        if h.get('guia'):
            ligacoes.append(link_externo(h['guia'], 'Guia do anfitrião'))
        fatos = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (e(a), e(t)) for a, t in x['fatos'])
        itens.append(
            '<article class="hosp-item c-%s" data-etapa="%s"><header><h3>%s</h3><p>%s a %s, %s</p>'
            '<p class="hosp-valor"><b>%s</b> <small>%s</small></p></header><p class="hosp-end">%s</p>'
            '<dl class="pares">%s<div class="falta"><dt>Falta</dt><dd>%s</dd></div></dl><p class="plinks">%s</p></article>'
            % (et['cidade'], et['id'], e(b['nome']), dm(h['checkin']), dm(h['checkout']),
               '1 noite' if int(h['noites']) == 1 else '%d noites' % h['noites'],
               reais(h['total'], 0 if float(h['total']).is_integer() else 2), VALOR_NOTA.get(et['id'], 'para o grupo'),
               e(b['endereco']), fatos, e(x['falta']), ''.join(ligacoes)))
    total = sum(h.get('total') or 0 for h in ativas)
    historico = ''.join(
        '<li><b>%s</b><span>%s a %s, %s</span></li>'
        % (e(h['hotel']), dm(h['checkin']), dm(h['checkout']), reais(h['total']))
        for h in ctx.djs['hospedagem']['b'] if h.get('cancelada'))
    return ''.join(abas), ''.join(itens), reais(total, 2), '<ul class="historico-lista">%s</ul>' % historico


VALOR_NOTA = {'kyoto': 'aproximado, pago em ienes', 'tokyo': 'a conferir no comprovante',
              'osaka_final': 'pago'}


def limpar_url(url):
    """Tira os parâmetros de rastreio e de sessão que Booking e Airbnb colam no endereço."""
    return re.sub(r'\?.*$', '', url) if re.search(r'booking\.com|airbnb\.', url) else url


# ------------------------------------------------------------------ preparação
def checklist(ctx, valores):
    p = ctx.cfg['preparacao']
    legado = {'compra-' + i['id']: [i['legado']] for i in ctx.compras['itens'] if i.get('legado')}

    def grupo(g, k, prefixo):
        itens = []
        for i in g['itens']:
            if i['legado']:
                legado[i['id']] = i['legado']
            texto = e(i['texto'])
            for chave, valor in valores.items():
                texto = texto.replace('{%s}' % chave, valor)
            if re.search(r'\{\w+\}', texto):
                raise SystemExit('paginas.json: valor desconhecido em %s' % i['id'])
            extra = ('<p class="tarefa-link">%s</p>' % link(i['link'], i['linkTexto'])) if i.get('link') else ''
            itens.append(
                '<li class="tarefa" id="%s"><input type="checkbox" id="m-%s" data-marca="%s">'
                '<div><label for="m-%s">%s</label><p>%s</p>%s</div></li>'
                % (i['id'], i['id'], i['id'], i['id'], e(i['nome']), texto, extra))
        return ('<section class="tarefas" aria-labelledby="%s-%d"><h2 id="%s-%d">%s</h2><ul>%s</ul></section>'
                % (prefixo, k, prefixo, k, e(g['titulo']), ''.join(itens)))

    antes = ''.join(grupo(g, k, 'antes') for k, g in enumerate(p['antes']))
    mala = ''.join(grupo(g, k, 'mala') for k, g in enumerate(p['mala']))
    casa = '<dl class="pares">%s</dl>' % ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (e(a), e(b)) for a, b in p['emCasa'])
    ids = [i['id'] for g in p['antes'] + p['mala'] for i in g['itens']]
    if len(ids) != len(set(ids)):
        raise SystemExit('paginas.json: id repetido no checklist')
    return antes, mala, casa, ids, legado


# ------------------------------------------------------------------ guias
def lista_guia(ctx, chave):
    partes = []
    itens = ctx.cfg[chave]
    for cid in ('osaka', 'kyoto', 'fuji', 'tokyo'):
        daqui = [i for i in itens if i['cidade'] == cid]
        if not daqui:
            continue
        linhas = []
        for i in daqui:
            url = ctx.url_parada(i['visita'], i['parada'])
            reserva = ('<a class="link-simples" href="ingressos.html#%s">Como reservar %s</a>' % (i['compra'], ic('seta'))
                       ) if i.get('compra') else ''
            linhas.append('<li><a class="guia-dia" href="%s"><time datetime="%s">%s</time></a>'
                          '<div><h4><a href="%s">%s</a></h4><p>%s</p>%s</div></li>'
                          % (url, i['visita'], dm(i['visita']), url, e(i['nome']), e(i['texto']), reserva))
        partes.append('<section class="guia-cidade c-%s"><h3>%s</h3><ol>%s</ol></section>'
                      % (cid, CIDADES[cid], ''.join(linhas)))
    return ''.join(partes)


# ------------------------------------------------------------------ Seul
EIXO = (5, 25)      # das 5h à 1h do dia seguinte
TIPOS_FAIXA = [('seul', 'Passeio em Seul'), ('voo', 'Voo'), ('chao', 'Trem, imigração e espera'),
               ('noite', 'Noite no hotel')]


def _h(hhmm):
    h, m = hhmm.split(':')
    return int(h) + int(m) / 60.0


def _por_extenso(horas):
    h, m = int(horas), int(round((horas % 1) * 60))
    return '%d horas' % h if not m else '%dh%02d' % (h, m)


def seul(ctx):
    d = ctx.cfg['seul']
    uteis = {}
    ini, fim = EIXO
    linhas = []
    for f in d['faixas']:
        uteis[f['id']] = sum(_h(p[1]) - _h(p[0]) for l in f['linhas'] for p in l['partes'] if p[2] == 'seul')
        partes = []
        for l in f['linhas']:
            blocos_ = []
            for a, z, tipo, texto in l['partes']:
                if tipo not in dict(TIPOS_FAIXA) or _h(a) < ini or _h(z) > fim or _h(a) >= _h(z):
                    raise SystemExit('paginas.json: faixa de Seul inválida em %s: %s a %s' % (f['nome'], a, z))
                dica = '%s às %s: %s' % (hora(a), hora('%d:%s' % (int(z[:2]) % 24, z[3:])), texto)
                dentro = {'seul': '<b>%s</b>' % ('%dh%s' % (int(_h(z) - _h(a)), '30' if (_h(z) - _h(a)) % 1 else '')),
                          'voo': ic('aviao')}.get(tipo, '')
                blocos_.append(
                    '<li class="f-%s" style="left:%.2f%%;width:%.2f%%" data-dica="%s"><span aria-hidden="true">%s</span>'
                    '<span class="visually-hidden">%s</span></li>'
                    % (tipo, (_h(a) - ini) * 100.0 / (fim - ini), (_h(z) - _h(a)) * 100.0 / (fim - ini),
                       e(dica), dentro, e(dica)))
            partes.append('<div class="faixa-dia"><span>%s</span><ol>%s</ol></div>' % (l['dia'], ''.join(blocos_)))
        linhas.append('<section class="faixa"><header><h3>%s</h3><p><b>%s</b> em Seul</p></header>%s</section>'
                      % (e(f['nome']), _por_extenso(uteis[f['id']]), ''.join(partes)))
    marcas = ''.join('<span style="left:%.2f%%">%sh</span>' % ((h - ini) * 100.0 / (fim - ini), h % 24)
                     for h in range(6, fim, 3))
    legenda = ''.join('<li class="f-%s"><i aria-hidden="true"></i>%s</li>' % t for t in TIPOS_FAIXA)
    faixas = ('<ul class="faixa-legenda">%s</ul><div class="faixas" id="faixas">%s'
              '<div class="faixa-eixo" aria-hidden="true"><div>%s</div></div></div>' % (legenda, ''.join(linhas), marcas))

    rotas_ = []
    for r in d['rotas']:
        if len(r['trechos']) != len(r['cidades']) - 1:
            raise SystemExit('paginas.json: rota de Seul incompleta em %s' % r['nome'])
        passos = []
        for k, cidade in enumerate(r['cidades']):
            passos.append('<li class="rota-cidade%s">%s</li>' % (' rota-passa' if cidade == 'Seul' else '', e(cidade)))
            if k < len(r['trechos']):
                icone, meio, quando = r['trechos'][k]
                passos.append('<li class="rota-trecho">%s<span><span class="visually-hidden">%s, </span>%s</span></li>'
                              % (ic(icone), e(meio), e(quando)))
        rotas_.append('<li><h3>%s</h3><ol class="rota">%s</ol></li>' % (e(r['nome']), ''.join(passos)))

    troca = {'doisHoras': _por_extenso(uteis['dois']), 'umHoras': _por_extenso(uteis['um']),
             'tardeHoras': _por_extenso(uteis['tarde'])}

    def com_horas(s):
        for k, v in troca.items():
            s = s.replace('{%s}' % k, v)
        return e(s)
    comparacao = ''.join('<tr><th scope="row">%s</th><td data-r="Dois dias">%s</td><td data-r="Um dia">%s</td></tr>'
                         % tuple(com_horas(x) for x in l) for l in d['comparacao'])

    def pares(itens):
        return '<dl class="pares">%s</dl>' % ''.join(
            '<div><dt>%s</dt><dd>%s</dd></div>' % (e(a), e(b)) for a, b in itens)
    voos_ = ''.join('<tr><th scope="row">%s</th><td>%s</td><td>%s</td></tr>' % tuple(e(x) or '—' for x in l)
                    for l in d['voos'])
    rotas = {}
    for nome, rota, url in d['comprar']:
        rotas.setdefault(rota, []).append('<a href="%s" target="_blank" rel="noopener">%s</a>' % (e(url), e(nome)))
    comprar = ' '.join('%s: %s.' % (e(rota), ' ou '.join([', '.join(l[:-1]), l[-1]] if len(l) > 1 else l))
                       for rota, l in rotas.items())
    return dict(troca, **{
        'seulRotas': '<ul class="rotas">%s</ul>' % ''.join(rotas_),
        'seulFaixas': faixas, 'seulComparacao': comparacao,
        'seulDois': ''.join('<section><h3>%s</h3>%s</section>' % (e(dia), linha_datas(itens)) for dia, itens in d['dois']),
        'seulUm': ''.join('<h3>%s</h3>%s' % (e(dia), linha_datas(itens)) for dia, itens in d['um']),
        'seulMudancas': ''.join('<section><h3>%s</h3><ul>%s</ul></section>'
                                % (e(t), ''.join('<li>%s</li>' % e(i) for i in itens)) for t, itens in d['mudancas']),
        'seulDocumentos': pares(d['documentos']), 'seulPrazos': linha_datas(d['prazos']),
        'seulComprar': comprar,
        'seulDescartadas': pares(d['descartadas']), 'seulVoos': voos_,
        'seulConfirmar': ''.join('<li>%s</li>' % e(i) for i in d['confirmar']),
        'seulFontes': ''.join('<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (e(u), e(n))
                              for n, u in d['fontes']),
    })


# ------------------------------------------------------------------ créditos
def creditos(fotos):
    vistos, partes = set(), []
    for f in fotos:
        if f['pagina'] in vistos:
            continue
        vistos.add(f['pagina'])
        autor = re.sub(r'^https?://(www\.)?flickr\.com/photos/(\w+)/?$', r'\2 (Flickr)', f['autor'])
        partes.append('<a href="%s" target="_blank" rel="noopener">%s</a>, %s (<a href="%s" target="_blank" rel="noopener">%s</a>)'
                      % (e(f['pagina']), e(f['legenda']), autor if '&amp;' in autor else e(autor), e(f['licurl']), e(f['lic'])))
    return 'Fotos do Wikimedia Commons: ' + '; '.join(partes) + '.' if partes else ''


def blocos(djs, geo, fpar, cred, etapas, compras, universal=False):
    """Monta tudo e devolve (blocos por nome, créditos por página, chaves do checklist)."""
    ctx = Contexto(djs, geo, fpar, cred, etapas, compras, universal)
    km_pe = [d['total'].get('km_pe') or 0 for d in ctx.dias]
    pico = max(range(len(km_pe)), key=lambda k: km_pe[k])
    valores = {
        'kmPe': num(resumo_valor(ctx, 'caminhada total')),
        'kmPeDia': num(resumo_valor(ctx, 'caminhada total') / len(ctx.dias), 1),
        'kmPePico': num(km_pe[pico], 1), 'diaPico': dm(ctx.dias[pico]['data']),
        'kmTotal': num(resumo_valor(ctx, 'distância total')),
    }
    b = {k: v for k, v in valores.items() if not k.endswith('Pico')}
    cred_pagina = {}

    ctx.usadas = [ctx.foto('hero')]
    b['prazos'], b['etapasHome'], b['custos'], b['pendencias'] = (
        prazos(ctx), etapas_home(ctx), custos(ctx), pendencias(ctx))
    cred_pagina['inicio'] = creditos(ctx.usadas)

    ctx.usadas = []
    b['roteiroAbas'], b['roteiroEtapas'] = cartoes(ctx)
    b['chuva'], b['notas'] = chuva(ctx), notas(ctx)
    cred_pagina['roteiro'] = creditos(ctx.usadas)

    b['voos'], b['voosNotas'], b['trechos'], b['percurso'] = voos(ctx), voos_notas(ctx), trechos(ctx), percurso(ctx)
    b['malasPlano'], b['malasPrecos'] = malas(ctx)
    b['hospAbas'], b['hospedagens'], b['hospTotal'], b['hospHistorico'] = hospedagens(ctx)

    b['prepAntes'], b['prepMala'], b['emCasa'], ids, legado = checklist(ctx, valores)
    b['comer'], b['comprar'] = lista_guia(ctx, 'comer'), lista_guia(ctx, 'compras')
    b.update(seul(ctx))

    for k, v in ing.pagina(compras, ctx.num).items():
        b['ing' + k[0].upper() + k[1:]] = str(v)
    extenso = EXTENSO[int(b['ingNAntes'])]
    b['ingNAntesExtenso'], b['ingNAntesMaiusculo'] = extenso, extenso.capitalize()
    chaves = ids + ['compra-' + i['id'] for i in compras['itens']]
    chaves += ['compra-' + i['alternativa']['id'] for i in compras['itens'] if i.get('alternativa')]
    return b, cred_pagina, {'chaves': chaves, 'legado': legado}
