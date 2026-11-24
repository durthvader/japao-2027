# -*- coding: utf-8 -*-
"""Gera as páginas temáticas do roteiro (a partir de template.html + dados.json)
e um dia-NN.html para cada dia que tiver camada geográfica em mapa/pontos.json.

Uso:  python gerar_site.py
Reextrai a planilha sozinho se ela estiver mais nova que dados.json.
"""
import os, io, json, subprocess, sys, re, argparse
from html import escape as html_esc
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(os.path.dirname(BASE), 'Roteiro Japão.xlsx')
DADOS = os.path.join(BASE, 'dados.json')
TPL = os.path.join(BASE, 'template.html')
GEO_F = os.path.join(BASE, 'mapa', 'pontos.json')
DTPL = os.path.join(BASE, 'dia_template.html')
SHARED_CSS_F = os.path.join(BASE, 'core', 'shared.css')
SHARED_JS_F = os.path.join(BASE, 'core', 'shared.js')
OUT = os.path.join(BASE, 'index.html')

parser = argparse.ArgumentParser(description='Gera as páginas do roteiro Japão 2027.')
parser.add_argument('--usar-extrato-existente', action='store_true',
                    help='Usa o dados.json existente para revisar a apresentação.')
args = parser.parse_args()
if args.usar_extrato_existente and not os.path.exists(DADOS):
    parser.error('O arquivo dados.json precisa existir para usar esta opção.')

if not args.usar_extrato_existente and (not os.path.exists(DADOS) or os.path.getmtime(XLSX) > os.path.getmtime(DADOS)):
    print('planilha mudou — reextraindo...')
    subprocess.run([sys.executable, os.path.join(BASE, 'extrair.py')], check=True)

dados = io.open(DADOS, encoding='utf-8').read()
fotos = io.open(os.path.join(BASE, 'fotos', 'creditos.json'), encoding='utf-8').read()
tpl = io.open(TPL, encoding='utf-8').read()
shared_css = io.open(SHARED_CSS_F, encoding='utf-8').read() if os.path.exists(SHARED_CSS_F) else ''
shared_js = io.open(SHARED_JS_F, encoding='utf-8').read() if os.path.exists(SHARED_JS_F) else ''
# dados.json e o extrato cru da planilha; as decisoes tomadas depois vivem em
# ajustes.json e entram aqui, em memoria. dados.json nunca e reescrito.
import ajustes
djs = ajustes.aplicar(json.loads(dados))
import apresentacao
djs = apresentacao.preparar(djs)

# O payload vai inteiro para dentro do HTML, entao o que nao e para o grupo ler nao
# pode nem chegar la: 'motivo' e a justificativa de cada decisao e 'ajuste'/'ajustes'
# sao o historico de edicao. Ficam no ajustes.json, aqui no disco.
BASTIDOR = ('motivo', 'ajuste', 'ajustes')


def podar(o):
    if isinstance(o, dict):
        return dict((k, podar(v)) for k, v in o.items() if k not in BASTIDOR)
    if isinstance(o, list):
        return [podar(x) for x in o]
    return o
# mapa/lista.json e documento de trabalho, como o ajustes.json: a analise dos lugares
# salvos no Google Maps mora la e NAO entra no site. O que for aprovado vira parada de
# verdade por uma operacao em ajustes.json, escrita para quem le o roteiro.
dados = json.dumps(podar(djs), ensure_ascii=False, indent=1)

DESC = ('Roteiro da viagem ao Japão de 15/03 a 01/04/2027: 18 dias entre Osaka, '
        'Kyoto, Kawaguchiko e Tóquio, com programação diária, voos, hospedagens, '
        'mapa e guias.')
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'"
        "%3E%3Ctext y='26' font-size='26'%3E%F0%9F%97%BB%3C/text%3E%3C/svg%3E")

# O rateio individual entre os quatro ja vazou duas vezes neste repositorio, e das
# duas quem pegou foi o checar.js — depois de a pagina ja existir no disco. Esta
# trava vem antes: se qualquer um destes termos aparecer no HTML montado, o gerador
# para e nao escreve nada. Deliberadamente sem excecao.
PROIBIDO = ('Rogerio', 'Rogério', 'Gilson', 'Thiago', 'rogeriof86',
            'por casal para', 'aba Detalhado', 'aba Hospedagem')


def _travar(html, quem):
    achados = [t for t in PROIBIDO if t in html]
    if achados:
        raise SystemExit(
            'ABORTADO em %s: o texto contem %s.'
            ' Isto e bastidor ou o rateio individual, e nao pode ser publicado.'
            ' A causa quase sempre e uma troca de limpeza removida de ajustes.json'
            ' que ainda estava em uso.'
            % (quem, ', '.join(repr(a) for a in achados)))
    return html


def montar(pagina, head_extra, body_classe=''):
    """Corta o template em <head> (title + style) e <body> e embrulha no documento."""
    corte = pagina.index('</style>') + len('</style>')
    cabeca, corpo = pagina[:corte].strip(), pagina[corte:].strip()
    cabeca = cabeca.replace('/* __SHARED_CSS__ */', shared_css).replace('// __SHARED_JS__', shared_js)
    corpo = corpo.replace('/* __SHARED_CSS__ */', shared_css).replace('// __SHARED_JS__', shared_js)
    b_cls = f' class="{body_classe}"' if body_classe else ''
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{head_extra}
<meta name="theme-color" content="#EDEEF1" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0A0D13" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="{ICON}">
<script>try{{var _th=localStorage.getItem("jp27_theme")||localStorage.getItem("jp27tema")||localStorage.getItem("tema-japao");if(_th)document.documentElement.setAttribute("data-theme",_th);}}catch(e){{}}</script>
{cabeca}
</head>
<body{b_cls}>
{corpo}
</body>
</html>
'''

# ------------------------------------------------- mapas do dia (dia-NN.html)
# Cada pagina sai autocontida, com os dados embutidos: funciona no GitHub Pages
# e tambem aberta direto do disco, sem servidor.
CIDADE_NOMES = {
    'osaka': 'Osaka',
    'kyoto': 'Kyoto',
    'fuji': 'Kawaguchiko',
    'tokyo': 'Tóquio',
}

ETAPAS_DEF = [
    {
        'id': 'osaka',
        'nome': 'Osaka',
        'cidade': 'osaka',
        'cidadeNome': 'Osaka',
        'periodo': '15–17/03 · Dias 1–3',
        'inicio': '2027-03-15',
        'fim': '2027-03-17',
    },
    {
        'id': 'kyoto',
        'nome': 'Kyoto',
        'cidade': 'kyoto',
        'cidadeNome': 'Kyoto',
        'periodo': '18–21/03 · Dias 4–7',
        'inicio': '2027-03-18',
        'fim': '2027-03-21',
    },
    {
        'id': 'fuji',
        'nome': 'Kawaguchiko',
        'cidade': 'fuji',
        'cidadeNome': 'Kawaguchiko',
        'periodo': '22–23/03 · Dias 8–9',
        'inicio': '2027-03-22',
        'fim': '2027-03-23',
    },
    {
        'id': 'tokyo',
        'nome': 'Tóquio',
        'cidade': 'tokyo',
        'cidadeNome': 'Tóquio',
        'periodo': '24–29/03 · Dias 10–15',
        'inicio': '2027-03-24',
        'fim': '2027-03-29',
    },
    {
        'id': 'osaka_final',
        'nome': 'Osaka final',
        'cidade': 'osaka',
        'cidadeNome': 'Osaka',
        'periodo': '30/03–01/04 · Dias 16–18',
        'inicio': '2027-03-30',
        'fim': '2027-04-01',
    },
]

geo = (podar(apresentacao.limpar_textos(json.loads(io.open(GEO_F, encoding='utf-8').read())))
       if os.path.exists(GEO_F) else {})


def resolver_etapa(data_iso):
    for et in ETAPAS_DEF:
        if et['inicio'] <= data_iso <= et['fim']:
            return et
    raise ValueError('Data sem etapa definida: %s' % data_iso)


def montar_hospedagem_base(et):
    b = geo.get('_bases', {}).get(et['id'], {})
    return podar({
        'nome': b.get('nome', ''),
        'aprox': bool(b.get('aprox', False)),
        'gmaps': b.get('gmaps', ''),
        'endereco': b.get('endereco', ''),
        'etapaNome': et['nome'],
        'cidadeNome': et['cidadeNome'],
    })


def montar_etapas():
    res = []
    for et in ETAPAS_DEF:
        b = geo.get('_bases', {}).get(et['id'], {})
        res.append({
            'id': et['id'],
            'nome': et['nome'],
            'cidade': et['cidade'],
            'cidadeNome': et['cidadeNome'],
            'periodo': et['periodo'],
            'hospedagem': podar({
                'nome': b.get('nome', ''),
                'aprox': bool(b.get('aprox', False)),
                'gmaps': b.get('gmaps', ''),
                'endereco': b.get('endereco', ''),
            }),
        })
    return res


# ------------------------------------------------------------------- paginas do site
PAGINAS = [
    {
        'id': 'inicio',
        'arquivo': 'index.html',
        'label': 'Visão geral',
        'titulo': 'Japão 2027 — Visão geral da viagem',
        'desc': 'Datas, bases, pendências atuais, custos estimados e acessos do roteiro Japão 2027 (15/03 a 01/04/2027).',
    },
    {
        'id': 'roteiro',
        'arquivo': 'roteiro.html',
        'label': 'Dia a dia',
        'titulo': 'Dia a dia · Japão 2027',
        'desc': 'Lista dos 18 dias em 5 etapas (Osaka, Kyoto, Kawaguchiko, Tóquio e Osaka final), com alternativas de Plano B e notas da viagem.',
    },
    {
        'id': 'logistica',
        'arquivo': 'logistica.html',
        'label': 'Voos e hospedagens',
        'titulo': 'Voos e hospedagens · Japão 2027',
        'desc': 'Voos via Doha, reservas confirmadas, orientações de chegada e saída e histórico de alterações.',
    },
    {
        'id': 'mapa',
        'arquivo': 'mapa.html',
        'label': 'Mapa da viagem',
        'titulo': 'Mapa da viagem · Japão 2027',
        'desc': 'Percurso entre bases, atlas de paradas com filtros e timelapse dos 18 dias.',
    },
    {
        'id': 'guias',
        'arquivo': 'guias.html',
        'label': 'Guias',
        'titulo': 'Guias de alimentação e compras · Japão 2027',
        'desc': 'Onde comer por bairro, horários, regras à mesa, lojas e orientações de tax-free.',
    },
    {
        'id': 'preparacao',
        'arquivo': 'preparacao.html',
        'label': 'Preparar a viagem',
        'titulo': 'Preparar a viagem · Japão 2027',
        'desc': 'Prazos de ingressos e transportes, documentos exigidos e lista de bagagem.',
    },
]

PAGINAS.sort(key=lambda p: 0 if p['id'] == 'inicio' else 1)
# O financeiro possui aplicação própria e API autenticada. Este item só cria o
# acesso no menu; ele não faz parte das seções nem dos dados do roteiro público.
NAVEGACAO = PAGINAS + [
    {'id': 'financeiro', 'arquivo': 'financeiro/index.html', 'label': 'Financeiro'},
]

MOBILE_PRIMARY = [
    ('inicio', 'index.html', 'Início'),
    ('roteiro', 'roteiro.html', 'Roteiro'),
    ('mapa', 'mapa.html', 'Mapa'),
    ('preparacao', 'preparacao.html', 'Preparar'),
]
MOBILE_DRAWER = [
    ('logistica', 'logistica.html', 'Voos e hospedagens'),
    ('guias', 'guias.html', 'Guias (Comer e Compras)'),
    ('financeiro', 'financeiro/index.html', 'Financeiro'),
]

NAV_ICONS = {
    'inicio': '<rect x="3" y="3" width="7" height="7" rx="1.4"/><rect x="14" y="3" width="7" height="7" rx="1.4"/><rect x="3" y="14" width="7" height="7" rx="1.4"/><rect x="14" y="14" width="7" height="7" rx="1.4"/>',
    'roteiro': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 11h18m-13 4h2m4 0h2"/>',
    'logistica': '<path d="m22 2-7 20-4-9-9-4 20-7ZM11 13 22 2"/>',
    'mapa': '<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6zm6-3v15m6-12v15"/>',
    'guias': '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    'preparacao': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="m7 12 3 3 7-7"/>',
    'financeiro': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
}

ICON_MOON = '<svg class="icon icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10Z"/></svg>'
ICON_SUN = '<svg class="icon icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1"/></svg>'
ICON_PRINT = '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6M6 17H3V9h18v8h-3M6 14h12v7H6z"/></svg>'


def _nav_icon(pid):
    path_d = NAV_ICONS.get(pid, NAV_ICONS['inicio'])
    return (
        '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        f'{path_d}</svg>'
    )


def render_topbar(active_id, sub_label=''):
    base_label = next((p['label'] for p in NAVEGACAO if p['id'] == active_id), 'Roteiro')
    crumb = f'A viagem <span aria-hidden="true">/</span> {html_esc(base_label)}'
    if sub_label:
        crumb += f' <span aria-hidden="true">/</span> {html_esc(sub_label)}'
    return (
        '<header class="topbar">\n'
        '  <a class="mobile-brand" href="index.html">Japão 2027<span>ROTEIRO DE VIAGEM</span></a>\n'
        f'  <div class="breadcrumb" id="breadcrumb">{crumb}</div>\n'
        '  <div class="top-actions">\n'
        '    <span class="online-state" data-online-state><i></i><span data-online-label>Roteiro disponível</span></span>\n'
        f'    <button type="button" class="icon-button" data-theme-toggle aria-pressed="false" aria-label="Ativar tema escuro" title="Trocar tema">{ICON_MOON}{ICON_SUN}</button>\n'
        f'    <button type="button" class="icon-button" data-print-btn aria-label="Imprimir esta página" title="Imprimir">{ICON_PRINT}</button>\n'
        '  </div>\n'
        '</header>'
    )


def render_nav(active_id):
    total_dias = len(djs.get('dias', []))
    side_links = ''.join(
        f'<a href="{p["arquivo"]}"'
        f'{" class=\"active\" aria-current=\"page\"" if p["id"] == active_id else ""}>'
        f'{_nav_icon(p["id"])}<span>{html_esc(p["label"])}</span>'
        f'{f"<span class=\"nav-count\">{total_dias}</span>" if p["id"] == "roteiro" else ""}'
        f'</a>'
        for p in NAVEGACAO
    )
    nav_sidebar = (
        '<aside class="sidebar" aria-label="Navegação principal">\n'
        '  <a class="brand" href="index.html">\n'
        '    <span class="brandmark" aria-hidden="true">日</span>\n'
        '    <span>Japão 2027<span class="brand-sub">ROTEIRO DE VIAGEM</span></span>\n'
        '  </a>\n'
        '  <p class="nav-label">SEU ROTEIRO</p>\n'
        '  <nav class="sidebar-nav" aria-label="Seções do site">\n'
        f'    {side_links}\n'
        '  </nav>\n'
        '  <div class="sidebar-bottom">\n'
        '    <button type="button" class="sidebar-theme-btn" data-theme-toggle aria-pressed="false" aria-label="Ativar tema escuro">\n'
        '      <span aria-hidden="true">◐</span>\n'
        '      <span data-theme-label>Tema escuro</span>\n'
        '    </button>\n'
        '    <span class="side-date">15 MAR — 01 ABR 2027</span>\n'
        '  </div>\n'
        '</aside>'
    )

    drawer_active = any(pid == active_id for pid, _, _ in MOBILE_DRAWER)
    bot_links = ''.join(
        f'<a href="{href}"'
        f'{" class=\"active\" aria-current=\"page\"" if pid == active_id else ""}>'
        f'<span>{html_esc(label)}</span></a>'
        for pid, href, label in MOBILE_PRIMARY
    )
    more_cls = ' class="has-active"' if drawer_active else ''
    drawer_links = ''.join(
        f'<a href="{href}"'
        f'{" class=\"active\" aria-current=\"page\"" if pid == active_id else ""}>'
        f'{html_esc(label)}</a>'
        for pid, href, label in MOBILE_DRAWER
    )
    nav_mobile = (
        '<nav class="bottom-nav" aria-label="Navegação no celular">\n'
        f'  {bot_links}\n'
        f'  <button type="button" id="moreNavBtn"{more_cls} aria-expanded="false" aria-controls="mobile-more-drawer"><span>Mais</span></button>\n'
        '</nav>\n'
        '<div class="more-drawer-backdrop" id="moreDrawerBackdrop" hidden></div>\n'
        '<div class="more-drawer" id="mobile-more-drawer" role="dialog" aria-modal="true" aria-labelledby="moreDrawerTitle" hidden>\n'
        '  <div class="more-drawer-head">\n'
        '    <h2 id="moreDrawerTitle">Mais opções</h2>\n'
        '    <button type="button" class="more-drawer-close" id="moreDrawerClose" aria-label="Fechar menu">✕</button>\n'
        '  </div>\n'
        '  <nav class="more-drawer-links" aria-label="Outras seções">\n'
        f'    {drawer_links}\n'
        '  </nav>\n'
        '  <div class="more-drawer-footer">\n'
        '    <button type="button" class="sidebar-theme-btn" data-theme-toggle aria-pressed="false" aria-label="Ativar tema escuro">\n'
        '      <span aria-hidden="true">◐</span>\n'
        '      <span data-theme-label>Tema escuro</span>\n'
        '    </button>\n'
        '  </div>\n'
        '</div>'
    )
    return nav_sidebar, nav_mobile


mapeados = []
atlas = []      # todas as paradas dos 18 dias, para o Atlas em mapa.html


def gerar_dias():
    if not (geo and os.path.exists(DTPL)):
        return
    tok_ini = tpl.index('/* ============ TOKENS')
    if '/* === TOKENS_END === */' in tpl:
        tok_fim = tpl.index('/* === TOKENS_END === */')
    else:
        tok_fim = tpl.index('/* ============ PAPEL DE PAREDE')
    tokens = tpl[tok_ini:tok_fim].strip()
    dtpl = io.open(DTPL, encoding='utf-8').read()
    fpar_f = os.path.join(BASE, 'fotos', 'paradas.json')
    fpar = json.loads(io.open(fpar_f, encoding='utf-8').read()) if os.path.exists(fpar_f) else {}
    dias_list = djs['dias']
    for n, dia in enumerate(dias_list, 1):
        g = geo.get(dia['data'])
        if not g:
            continue
        # 'ativ' e um pedaco do nome da atividade; vira indice aqui, para o mapa
        # nao depender da posicao dela na planilha.
        for par in g['paradas']:
            if 'ativ' not in par:
                continue
            achou = [k for k, a in enumerate(dia['atividades'])
                     if par['ativ'].lower() in a['nome'].lower()]
            if not achou:
                raise SystemExit('mapa %s: nao achei a atividade "%s"'
                                 % (dia['data'], par['ativ']))
            if len(achou) > 1:
                # antes o gerador pegava o primeiro em silencio: foi assim que o
                # pino do check-in em Osaka virou o do Shinkansen, porque
                # "Shin-Osaka" tambem esta dentro de "SHINKANSEN ... Shin-Osaka".
                raise SystemExit(
                    'mapa %s: "%s" casa com mais de uma atividade (%s). Use um '
                    'pedaco de nome que so sirva para uma.'
                    % (dia['data'], par['ativ'],
                       ' | '.join(dia['atividades'][k]['nome'] for k in achou)))
            par['ai'] = achou[0]

        # O atlas junta as paradas dos 18 dias num mapa so. Aproveita este laco
        # porque aqui o 'ativ' ja virou indice e a atividade esta em maos.
        for par in g['paradas']:
            if par.get('ai') is None or par.get('tipo') == 'base':
                continue
            a = dia['atividades'][par['ai']]
            chave = '%s-%s' % (dia['data'], par['id'])
            info_foto = fpar.get(chave, {})
            tem_foto = bool(info_foto.get('arq'))
            atlas.append({
                'nome': a['nome'],
                'lat': par['lat'], 'lng': par['lng'],
                'tipo': par.get('tipo') or 'outro',
                'cidade': dia.get('cidade') or '',
                'area': a.get('area') or '',
                'bebe': a.get('bebe') or '',
                'hora': par.get('hora') or '',
                'dia': n,
                'data': dia['data'],
                'url': 'dia-%02d.html' % n,
                'foto': ('fotos/' + info_foto['arq']) if tem_foto else '',
                'autor': info_foto.get('autor', '') if tem_foto else '',
                'lic': info_foto.get('lic', '') if tem_foto else '',
                'licurl': info_foto.get('licurl', '') if tem_foto else '',
                'pagina': info_foto.get('pagina', '') if tem_foto else '',
            })

        # Navegacao dia anterior / proximo dia
        def _step_nav(idx, direcao):
            is_prev = (direcao == 'prev')
            cls_dir = 'prev previous' if is_prev else 'next'
            label = 'Dia anterior' if is_prev else 'Próximo dia'
            chev = '<i class="day-step-chevron" aria-hidden="true" style="font-style:normal">%s</i>' % ('‹' if is_prev else '›')
            if idx < 0 or idx >= len(dias_list):
                sub = 'Início da viagem' if is_prev else 'Fim da viagem'
                return (
                    f'<span class="day-step {cls_dir} nav-disabled" aria-disabled="true">'
                    f'<span><strong>{label}</strong><small>{sub}</small></span>{chev}'
                    f'</span>'
                )
            alvo_dia = dias_list[idx]
            alvo_data = alvo_dia['data']
            alvo_num = idx + 1
            if alvo_data in geo:
                url = 'dia-%02d.html' % alvo_num
                tit = geo[alvo_data]['titulo']
            else:
                url = 'roteiro.html#dia%d' % alvo_num
                tit = 'Dia %d · %s' % (alvo_num, CIDADE_NOMES.get(alvo_dia.get('cidade', ''), alvo_dia.get('cidade', '').title()))
            dm = '%s/%s' % (alvo_data[8:10], alvo_data[5:7])
            cid_nome = CIDADE_NOMES.get(alvo_dia.get('cidade', ''), resolver_etapa(alvo_data)['cidadeNome'])
            tit_esc = html_esc(tit, quote=True)
            rel = 'prev' if is_prev else 'next'
            return (
                f'<a class="day-step {cls_dir}" rel="{rel}" href="{url}" title="{label}: {tit_esc}">'
                f'<span><strong>{label}</strong><small>{dm} · {html_esc(cid_nome)}</small></span>{chev}'
                f'</a>'
            )

        prev_step = _step_nav(n - 2, 'prev')
        next_step = _step_nav(n, 'next')
        topo_nav = f'{prev_step}{next_step}'
        fim_dia_nav = (
            f'<nav class="day-pagination day-pagination-bottom" aria-label="Navegar pelos dias">'
            f'{prev_step}{next_step}</nav>'
        )

        et_dia = resolver_etapa(dia['data'])
        dia_payload = podar(dia)
        dia_payload['etapaId'] = et_dia['id']
        dia_payload['etapaNome'] = et_dia['nome']
        dia_payload['hospedagemBase'] = montar_hospedagem_base(et_dia)
        nav_sidebar, nav_mobile = render_nav('roteiro')
        topbar_html = render_topbar('roteiro', f'Dia {n:02d}')

        pag = (dtpl.replace('__TOKENS__', tokens)
                   .replace('__TITULO__', g['titulo'])
                   .replace('__CIDADE__', dia['cidade'])
                   .replace('__NDIA__', str(n))
                   .replace('__TOTAL_DIAS__', str(len(dias_list)))
                   .replace('<!-- __NAV_SIDEBAR__ -->', nav_sidebar)
                   .replace('<!-- __TOPBAR__ -->', topbar_html)
                   .replace('<!-- __NAV_MOBILE__ -->', nav_mobile)
                   .replace('__TOPO_NAV__', topo_nav)
                   .replace('__FIM_DIA_NAV__', fim_dia_nav)
                   .replace('__DIA__', json.dumps(dia_payload, ensure_ascii=False))
                   .replace('__GEO__', json.dumps(g, ensure_ascii=False))
                   .replace('__FOTOS__', json.dumps(
                       {k.split('-', 3)[3]: v for k, v in fpar.items()
                        if k.startswith(dia['data'] + '-')}, ensure_ascii=False)))
        head = ('<meta name="description" content="Mapa do dia %d da viagem ao Japão: %s.">'
                % (n, html_esc(g['titulo'], quote=True)))
        alvo = os.path.join(BASE, 'dia-%02d.html' % n)
        _html = _travar(montar(pag, head), 'dia-%02d.html' % n)
        io.open(alvo, 'w', encoding='utf-8', newline='\n').write(_html)
        mapeados.append(n)
        print('OK  dia-%02d.html  %s bytes' % (n, os.path.getsize(alvo)))


gerar_dias()


def podar_dias_mapa(dias):
    res = []
    for d in dias:
        ativs = [a for a in d.get('atividades', [])
                 if (re.search(r'^(TRANSFER|SHINKANSEN)', a.get('nome', ''), re.I) and d.get('transicao'))
                 or a.get('nome', '').startswith('KIX →')]
        if ativs:
            res.append({'cidade': d.get('cidade'), 'transicao': d.get('transicao'), 'atividades': ativs})
    return res


def podar_dias_timelapse(dias):
    res = []
    for d in dias:
        res.append({
            'cidade': d.get('cidade'), 'base': d.get('base'), 'data': d.get('data'),
            'semana': d.get('semana'), 'total': d.get('total'),
            'atividades': [{'periodo': a.get('periodo'), 'nome': a.get('nome')} for a in d.get('atividades', [])[:5]]
        })
    return res


def obter_dados_pagina(pid):
    if pid == 'inicio':
        return {'resumo': podar(djs.get('resumo', [])),
                'nDias': len(djs.get('dias', [])),
                'nParadas': sum(len(d.get('atividades', [])) for d in djs.get('dias', []))}
    elif pid == 'roteiro':
        dias_roteiro = []
        for d in podar(djs.get('dias', [])):
            d_copy = dict(d)
            g = geo.get(d_copy.get('data', ''), {})
            et = resolver_etapa(d_copy['data'])
            d_copy['tituloDia'] = g.get('titulo', d_copy.get('base', ''))
            d_copy['resumoDia'] = g.get('resumo', '')
            d_copy['etapaId'] = et['id']
            d_copy['etapaNome'] = et['nome']
            dias_roteiro.append(d_copy)
        return {'dias': dias_roteiro, 'etapas': montar_etapas(), 'notas': podar(djs.get('notas', []))}
    elif pid == 'logistica':
        return {'voos': podar(djs.get('voos', [])),
                'voosNotas': podar(djs.get('voosNotas', [])),
                'hospedagem': podar(djs.get('hospedagem', {})),
                'etapas': montar_etapas()}
    elif pid == 'mapa':
        dias_p = podar(djs.get('dias', []))
        return {'dias': podar_dias_timelapse(dias_p),
                'pernasDias': podar_dias_mapa(dias_p),
                'pontos': atlas}
    elif pid == 'guias' or pid == 'preparacao':
        return {}
    return {}


for marca in ('__DADOS__', '__FOTOS__', '__MAPAS__'):
    assert marca in tpl, 'template.html perdeu o marcador ' + marca
tpl = tpl.replace('__FOTOS__', fotos)

secoes = {}
for m in re.finditer(r'<!-- SECAO:(\w+) -->([\s\S]*?)<!-- /SECAO:\1 -->', tpl):
    secoes[m.group(1)] = m.group(2).strip()

for p in PAGINAS:
    assert p['id'] in secoes, f'Seção {p["id"]} não encontrada em template.html'

shell = re.sub(r'<!-- SECOES_INICIO -->[\s\S]*?<!-- SECOES_FIM -->', '__CONTEUDO__', tpl)

for pag in PAGINAS:
    nav_sidebar, nav_mobile = render_nav(pag['id'])
    topbar_html = '' if pag['id'] == 'inicio' else render_topbar(pag['id'])
    conteudo = secoes[pag['id']]
    dados_pag_str = json.dumps(obter_dados_pagina(pag['id']), ensure_ascii=False)
    mapas_pag_str = json.dumps(mapeados) if pag['id'] == 'roteiro' else '[]'

    pag_tpl = (shell.replace('__CONTEUDO__', conteudo)
                    .replace('__TITULO__', pag['titulo'])
                    .replace('<!-- __NAV_SIDEBAR__ -->', nav_sidebar)
                    .replace('<!-- __TOPBAR__ -->', topbar_html)
                    .replace('<!-- __NAV_MOBILE__ -->', nav_mobile)
                    .replace('__DADOS__', dados_pag_str)
                    .replace('__MAPAS__', mapas_pag_str))
    head = (f'<meta name="description" content="{pag["desc"]}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{pag["titulo"]}">\n'
            f'<meta property="og:description" content="{pag["desc"]}">\n'
            f'<meta property="og:locale" content="pt_BR">\n'
            f'<link rel="apple-touch-icon" href="{ICON}">')
    # mapa.html inclui o Atlas em Leaflet; as demais paginas nao carregam nada extra
    if pag['id'] == 'mapa':
        LF = 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/'
        head += ('<link rel="stylesheet" href="' + LF + 'leaflet.min.css">'
                 '<script src="' + LF + 'leaflet.min.js"></script>')
    body_cls = 'has-hero' if pag['id'] == 'inicio' else ''
    alvo = os.path.join(BASE, pag['arquivo'])
    _html = _travar(montar(pag_tpl, head, body_cls), pag['arquivo'])
    io.open(alvo, 'w', encoding='utf-8', newline='\n').write(_html)
    print('OK  %-15s %s bytes' % (pag['arquivo'], f'{os.path.getsize(alvo):,}'.replace(',', '.')))
