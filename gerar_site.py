# -*- coding: utf-8 -*-
"""Gera as páginas gerais do roteiro (template.html), um dia-NN.html para cada dia
(dia_template.html), o calendário de compras (ingressos.ics), a agenda dos avisos do celular
(app/avisos.json, pelo avisos.py) e a lista do que o app guarda (app/arquivos.json, pelo
aparelho.py).

Camadas, nesta ordem: dados.json (extrato da planilha) → ajustes.json → otimizacao.json
(programa dos dias reorganizados) → apresentacao.py (textos). O ingressos.json traz as
compras, e o paginas.json, os textos das páginas gerais. O paginas.py transforma tudo em
blocos de HTML, que entram no template.html onde houver {{nome}}.

Uso:  python gerar_site.py
Reextrai a planilha sozinho se ela estiver mais nova que dados.json.
"""
import os, io, json, subprocess, sys, re, argparse, math, datetime, copy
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
MAPA_CSS_F = os.path.join(BASE, 'core', 'mapa.css')
ICONES_F = os.path.join(BASE, 'core', 'icones.svg')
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
creditos_fotos = json.loads(io.open(os.path.join(BASE, 'fotos', 'creditos.json'), encoding='utf-8').read())
tpl = io.open(TPL, encoding='utf-8').read()
shared_css = io.open(SHARED_CSS_F, encoding='utf-8').read() if os.path.exists(SHARED_CSS_F) else ''
shared_js = io.open(SHARED_JS_F, encoding='utf-8').read() if os.path.exists(SHARED_JS_F) else ''
shared_js += '\n' + io.open(os.path.join(BASE, 'core', 'escolhas.js'), encoding='utf-8').read()
# pinos e baloes: so nas paginas que abrem mapa
mapa_css = io.open(MAPA_CSS_F, encoding='utf-8').read().split('*/\n', 1)[1].rstrip('\n')
# sprite de icones: vai inteiro no comeco do <body>, e as paginas usam <use href="#i-...">
icones = re.sub(r'>\s+<', '><', io.open(ICONES_F, encoding='utf-8').read().strip())
geo_bruto = json.loads(io.open(GEO_F, encoding='utf-8').read()) if os.path.exists(GEO_F) else {}
FPAR_F = os.path.join(BASE, 'fotos', 'paradas.json')
fpar = json.loads(io.open(FPAR_F, encoding='utf-8').read()) if os.path.exists(FPAR_F) else {}
# dados.json e o extrato cru da planilha e nunca e reescrito: as decisoes tomadas depois
# vivem em ajustes.json e otimizacao.json e entram em memoria.
import otimizacao
geo_original, fpar_usj = geo_bruto, dict(fpar)
djs, geo_bruto = otimizacao.montar(json.loads(dados), copy.deepcopy(geo_original), fpar)
djs_usj, geo_usj_bruto = otimizacao.montar(json.loads(dados), geo_original, fpar_usj, universal=True)
import ingressos
compras = ingressos.carregar(geo_bruto)
compras_usj = ingressos.carregar(geo_usj_bruto, universal=True)
import paginas
import viagem
import escolhas
import aparelho
import avisos

# O payload vai inteiro para dentro do HTML, entao o que nao e para o grupo ler nao
# pode nem chegar la: 'motivo' e a justificativa de cada decisao e 'ajuste'/'ajustes'
# sao o historico de edicao. Ficam no ajustes.json, aqui no disco.
# A classificação antiga de carrinho e canguru fica apenas no extrato.
BASTIDOR = ('motivo', 'ajuste', 'ajustes', 'bebe')


def podar(o):
    if isinstance(o, dict):
        return dict((k, podar(v)) for k, v in o.items() if k not in BASTIDOR)
    if isinstance(o, list):
        return [podar(x) for x in o]
    return o
# mapa/lista.json e documento de trabalho, como o ajustes.json: a analise dos lugares
# salvos no Google Maps mora la e NAO entra no site. O que for aprovado vira parada de
# verdade por uma operacao em ajustes.json, escrita para quem le o roteiro.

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
    cabeca = cabeca.replace('/* __SHARED_CSS__ */', shared_css).replace('/* __MAPA_CSS__ */', mapa_css)
    corpo = corpo.replace('// __SHARED_JS__', shared_js)
    corpo = re.sub(r'(US\$|R\$) (?=\d)', '\\1\u00a0', corpo)     # o valor nao quebra de linha
    corpo = corpo.replace('Wi-Fi', 'Wi\u2011Fi')                   # nem a palavra Wi-Fi, no hifen
    b_cls = f' class="{body_classe}"' if body_classe else ''
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
{head_extra}
<meta name="theme-color" content="#f6f5f0" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#172622" media="(prefers-color-scheme: dark)">
<meta name="color-scheme" content="light dark">
<meta name="robots" content="noindex, nofollow">
<link rel="icon" href="{ICON}">
{aparelho.no_head()}
<script>try{{var _th=localStorage.getItem("jp27_theme")||localStorage.getItem("jp27tema")||localStorage.getItem("tema-japao");if(_th)document.documentElement.setAttribute("data-theme",_th);if(localStorage.getItem("jp27_convite")==="0")document.documentElement.classList.add("sem-convite");}}catch(e){{}}</script>
{cabeca}
</head>
<body{b_cls}>
{icones}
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
# o endereço de cada cidade no mapa da viagem: mapa.html#toquio
CIDADE_SLUG = {'osaka': 'osaka', 'kyoto': 'kyoto', 'fuji': 'kawaguchiko', 'tokyo': 'toquio'}

ETAPAS_DEF = [
    {'id': 'osaka', 'nome': 'Osaka', 'cidade': 'osaka', 'inicio': '2027-03-15', 'fim': '2027-03-17'},
    {'id': 'kyoto', 'nome': 'Kyoto', 'cidade': 'kyoto', 'inicio': '2027-03-18', 'fim': '2027-03-21'},
    {'id': 'fuji', 'nome': 'Kawaguchiko', 'cidade': 'fuji', 'inicio': '2027-03-22', 'fim': '2027-03-23'},
    {'id': 'tokyo', 'nome': 'Tóquio', 'cidade': 'tokyo', 'inicio': '2027-03-24', 'fim': '2027-03-29'},
    {'id': 'osaka_final', 'nome': 'Osaka final', 'cidade': 'osaka', 'inicio': '2027-03-30', 'fim': '2027-04-01'},
]

geo = podar(geo_bruto)
geo_usj = podar(geo_usj_bruto)


def embutir(objeto):
    """Um único literal no script, mesmo quando o conteúdo traz trechos de HTML."""
    return json.dumps(objeto, ensure_ascii=False).replace('<', r'\u003c')


def sol(data_iso, lat, lng):
    """Nascer e pôr do sol no horário do Japão (fórmulas da NOAA, precisão de 1 minuto)."""
    d = datetime.date.fromisoformat(data_iso)
    jd = d.toordinal() + 1721424.5 + (12 - 9) / 24.0
    t = (jd - 2451545.0) / 36525.0
    rad, graus = math.radians, math.degrees
    l0 = (280.46646 + t * (36000.76983 + 0.0003032 * t)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    exc = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    c = (math.sin(rad(m)) * (1.914602 - t * (0.004817 + 0.000014 * t))
         + math.sin(rad(2 * m)) * (0.019993 - 0.000101 * t) + math.sin(rad(3 * m)) * 0.000289)
    ap = l0 + c - 0.00569 - 0.00478 * math.sin(rad(125.04 - 1934.136 * t))
    ob = (23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
          + 0.00256 * math.cos(rad(125.04 - 1934.136 * t)))
    dec = graus(math.asin(math.sin(rad(ob)) * math.sin(rad(ap))))
    y = math.tan(rad(ob / 2)) ** 2
    eq = 4 * graus(y * math.sin(2 * rad(l0)) - 2 * exc * math.sin(rad(m))
                   + 4 * exc * y * math.sin(rad(m)) * math.cos(2 * rad(l0))
                   - 0.5 * y * y * math.sin(4 * rad(l0)) - 1.25 * exc * exc * math.sin(2 * rad(m)))
    ha = graus(math.acos(math.cos(rad(90.833)) / (math.cos(rad(lat)) * math.cos(rad(dec)))
                         - math.tan(rad(lat)) * math.tan(rad(dec))))
    meio = 720 - 4 * lng - eq + 9 * 60

    def hm(minutos):
        n = int(round(minutos))
        return '%02d:%02d' % (n // 60, n % 60)
    return {'nasce': hm(meio - 4 * ha), 'poe': hm(meio + 4 * ha)}


def resolver_etapa(data_iso):
    for et in ETAPAS_DEF:
        if et['inicio'] <= data_iso <= et['fim']:
            return et
    raise ValueError('Data sem etapa definida: %s' % data_iso)


def montar_hospedagem_base(et):
    b = geo['_bases'][et['id']]
    return {
        'nome': b.get('nome', ''),
        'aprox': bool(b.get('aprox', False)),
        'gmaps': b.get('gmaps', ''),
        'endereco': b.get('endereco', ''),
        'etapaNome': et['nome'],
        'cidadeNome': CIDADE_NOMES[et['cidade']],
    }


NOITES = {1: 'uma noite', 2: 'duas noites', 3: 'três noites', 4: 'quatro noites', 7: 'sete noites'}


def montar_etapas():
    """As cinco etapas com a hospedagem e o resumo '18 a 22/03, quatro noites no Laon Inn'."""
    ativas = [h for h in djs['hospedagem']['a'] if not h.get('cancelada')]
    res = []
    for et, h in zip(ETAPAS_DEF, ativas):
        b = montar_hospedagem_base(et)
        ini, fim = h['checkin'], h['checkout']
        de = ini[8:10] if ini[5:7] == fim[5:7] else '%s/%s' % (ini[8:10], ini[5:7])
        res.append(dict(et, slug=CIDADE_SLUG[et['cidade']], hospedagem=b, resumo='%s a %s/%s, %s no %s' % (
            de, fim[8:10], fim[5:7], NOITES[int(h['noites'])], b['nome'])))
    return res


# ------------------------------------------------------------------- paginas do site
PAGINAS = [
    {
        'id': 'inicio', 'arquivo': 'index.html', 'label': 'Visão geral',
        'titulo': 'Japão 2027: visão geral da viagem',
        'desc': 'Próximas compras, etapas, custos e pendências da viagem ao Japão, de 15/03 a 01/04/2027.',
    },
    {
        'id': 'roteiro', 'arquivo': 'roteiro.html', 'label': 'Dia a dia',
        'titulo': 'Dia a dia · Japão 2027',
        'desc': 'Os 18 dias em cinco etapas: Osaka, Kyoto, Kawaguchiko, Tóquio e Osaka de novo, com alternativas para chuva.',
    },
    {
        'id': 'ingressos', 'arquivo': 'ingressos.html', 'label': 'Ingressos',
        'titulo': 'Ingressos e reservas · Japão 2027',
        'desc': 'O que comprar antes da viagem, com data e hora de Fortaleza, e o que deixar para o dia.',
    },
    {
        'id': 'logistica', 'arquivo': 'logistica.html', 'label': 'Voos e hospedagens',
        'titulo': 'Voos e hospedagens · Japão 2027',
        'desc': 'Voos por Doha, deslocamentos entre hospedagens, plano das malas e reservas.',
    },
    {
        'id': 'mapa', 'arquivo': 'mapa.html', 'label': 'Mapa da viagem',
        'titulo': 'Mapa da viagem · Japão 2027',
        'desc': 'A viagem toda, cada cidade e cada dia no mesmo mapa, com as paradas na ordem do programa.',
    },
    {
        'id': 'seul', 'arquivo': 'seul.html', 'label': 'Bate e volta a Seul',
        'titulo': 'Bate e volta a Seul · Japão 2027',
        'desc': 'Seul em um ou dois dias a partir do roteiro: voos, horas de passeio, custos, documentos e prazos.',
    },
    {
        'id': 'guias', 'arquivo': 'guias.html', 'label': 'Comida, compras e sumô',
        'titulo': 'Comida, compras e sumô · Japão 2027',
        'desc': 'Onde comer e comprar em cada cidade, tax-free e telefones de emergência.',
    },
    {
        'id': 'preparacao', 'arquivo': 'preparacao.html', 'label': 'Preparar a viagem',
        'titulo': 'Preparar a viagem · Japão 2027',
        'desc': 'Tarefas por prazo e lista da mala, com marcações salvas no navegador.',
    },
    {
        'id': 'app', 'arquivo': 'app.html', 'label': 'App no celular',
        'titulo': 'App no celular · Japão 2027',
        'desc': 'Como instalar o roteiro no celular e usar os dias, as fotos e os mapas sem internet.',
    },
]

# O financeiro possui aplicação própria e API autenticada. Este item só cria o
# acesso no menu; ele não faz parte das seções nem dos dados do roteiro público.
NAVEGACAO = PAGINAS + [
    {'id': 'financeiro', 'arquivo': 'financeiro/index.html', 'label': 'Financeiro'},
]

# No celular, quatro atalhos na barra e o resto na gaveta "Mais".
MOBILE_PRIMARY = [('inicio', 'Início'), ('roteiro', 'Roteiro'), ('ingressos', 'Ingressos'), ('mapa', 'Mapa')]
MOBILE_DRAWER = ['logistica', 'preparacao', 'guias', 'seul', 'app', 'financeiro']

NAV_ICONS = {
    'inicio': '<path d="M3 11.5 12 4l9 7.5M5.5 9.8V20h13V9.8M10 20v-6h4v6"/>',
    'roteiro': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 3v4m10-4v4M3 11h18m-13 4h2m4 0h2"/>',
    'ingressos': '<path d="M3 8.5V6.5A1.5 1.5 0 0 1 4.5 5h15A1.5 1.5 0 0 1 21 6.5v2a3.5 3.5 0 0 0 0 7v2a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 17.5v-2a3.5 3.5 0 0 0 0-7ZM14 5v3m0 3v2m0 3v3"/>',
    'logistica': '<path d="m22 2-7 20-4-9-9-4 20-7ZM11 13 22 2"/>',
    'seul': '<path d="M4 8h13m0 0-4-4m4 4-4 4M20 16H7m0 0 4-4m-4 4 4 4"/>',
    'mapa': '<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3V6zm6-3v15m6-12v15"/>',
    'guias': '<path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20"/>',
    'preparacao': '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="m7 12 3 3 7-7"/>',
    'app': '<rect x="7" y="2.5" width="10" height="19" rx="2.4"/><path d="M11 18.6h2"/>',
    'financeiro': '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/>',
    'mais': '<path d="M4 7h16M4 12h16M4 17h16"/>',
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


def _ativo(sim):
    return ' class="active" aria-current="page"' if sim else ''


BOTAO_TEMA = (
    '<button type="button" class="sidebar-theme-btn" data-theme-toggle aria-pressed="false" aria-label="Ativar tema escuro">'
    f'{ICON_MOON}{ICON_SUN}<span data-theme-label>Tema escuro</span></button>'
)
SETA = '<svg class="ic" aria-hidden="true"><use href="#i-seta"/></svg>'


def render_topbar(active_id, sub_label='', larga=False):
    pag = next(p for p in NAVEGACAO if p['id'] == active_id)
    atual = html_esc(pag['label'])
    if sub_label:
        atual = f'<a href="{pag["arquivo"]}">{atual}</a>{SETA}<span>{html_esc(sub_label)}</span>'
    else:
        atual = f'<span>{atual}</span>'
    return (
        f'<header class="topbar{" topbar-larga" if larga else ""}">\n'
        '  <a class="mobile-brand" href="index.html">Japão 2027</a>\n'
        f'  <div class="breadcrumb"><a href="index.html">Japão 2027</a>{SETA}{atual}</div>\n'
        '  <div class="top-actions">\n'
        '    <span class="online-state" data-online-state role="status"><i></i><span data-online-label></span></span>\n'
        f'    <button type="button" class="icon-button" data-theme-toggle aria-pressed="false" aria-label="Ativar tema escuro" title="Trocar tema">{ICON_MOON}{ICON_SUN}</button>\n'
        f'    <button type="button" class="icon-button" data-print-btn aria-label="Imprimir esta página" title="Imprimir">{ICON_PRINT}</button>\n'
        '  </div>\n'
        '</header>'
    )


def render_nav(active_id):
    por_id = {p['id']: p for p in NAVEGACAO}
    contagem = {'roteiro': (len(djs['dias']), 'dias'),
                'ingressos': (sum(1 for i in compras['itens'] if i['obrigatorio']), 'compras')}

    def conta(pid):
        if pid not in contagem:
            return ''
        n, nome = contagem[pid]
        alternativo = ''
        if pid == 'ingressos':
            total = sum(1 for i in compras_usj['itens'] if i['obrigatorio'])
            alternativo = f' data-conta-usj="{total}"'
        return f'<span class="nav-count"{alternativo}>{n}<span class="visually-hidden"> {nome}</span></span>'

    side_links = ''.join(
        f'<a href="{p["arquivo"]}"{_ativo(p["id"] == active_id)}>{_nav_icon(p["id"])}'
        f'<span>{html_esc(p["label"])}</span>{conta(p["id"])}</a>'
        for p in NAVEGACAO)
    nav_sidebar = (
        '<aside class="sidebar" aria-label="Navegação principal">\n'
        '  <a class="brand" href="index.html"><span class="brandmark" aria-hidden="true">日</span>Japão 2027</a>\n'
        f'  <nav class="sidebar-nav" aria-label="Seções do site">{side_links}</nav>\n'
        '  <div class="sidebar-bottom">\n'
        f'    {BOTAO_TEMA}\n'
        '    <span class="side-date">15/03 a 01/04/2027</span>\n'
        '  </div>\n'
        '</aside>'
    )

    bot_links = ''.join(
        f'<a href="{por_id[pid]["arquivo"]}"{_ativo(pid == active_id)}>{_nav_icon(pid)}<span>{label}</span></a>'
        for pid, label in MOBILE_PRIMARY)
    drawer_links = ''.join(
        f'<a href="{por_id[pid]["arquivo"]}"{_ativo(pid == active_id)}>{_nav_icon(pid)}{html_esc(por_id[pid]["label"])}</a>'
        for pid in MOBILE_DRAWER)
    more_cls = ' class="has-active"' if active_id in MOBILE_DRAWER else ''
    nav_mobile = (
        '<nav class="bottom-nav" aria-label="Navegação no celular">\n'
        f'  {bot_links}\n'
        f'  <button type="button" id="moreNavBtn"{more_cls} aria-expanded="false" aria-controls="mobile-more-drawer">{_nav_icon("mais")}<span>Mais</span></button>\n'
        '</nav>\n'
        '<div class="more-drawer-backdrop" id="moreDrawerBackdrop" hidden></div>\n'
        '<div class="more-drawer" id="mobile-more-drawer" role="dialog" aria-modal="true" aria-labelledby="moreDrawerTitle" hidden>\n'
        '  <div class="more-drawer-head">\n'
        '    <h2 id="moreDrawerTitle">Mais páginas</h2>\n'
        '    <button type="button" class="more-drawer-close" id="moreDrawerClose" aria-label="Fechar menu"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>\n'
        '  </div>\n'
        f'  <nav class="more-drawer-links" aria-label="Outras seções">{drawer_links}</nav>\n'
        f'  <div class="more-drawer-footer">{BOTAO_TEMA}</div>\n'
        '</div>'
    )
    return nav_sidebar, nav_mobile


mapeados = []


def associar_atividades(dias, mapas):
    for dia in dias:
        g = mapas.get(dia['data'])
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
        viagem.numerar(g['paradas'])


def dados_dia(dia, mapas, fotos, bilhetes):
    """Os dois roteiros usam os mesmos filtros de privacidade e os mesmos cálculos."""
    data = dia['data']
    etapa = resolver_etapa(data)
    base = mapas['_bases'][etapa['id']]
    detalhes = dict(podar(dia), etapaId=etapa['id'], etapaNome=etapa['nome'],
                    hospedagemBase=montar_hospedagem_base(etapa),
                    sol=sol(data, base['lat'], base['lng']),
                    compras=ingressos.por_parada(bilhetes, data))
    cartoes = {k.split('-', 3)[3]: v for k, v in fotos.items() if k.startswith(data + '-')}
    return {'dia': detalhes, 'geo': mapas[data], 'fotos': cartoes}


catalogos = {'mapa': {}, 'roteiro': {}, 'inicio': {}}


def planos_dia(n, programa, parque=False):
    chave = str(n) + ('u' if parque else '')
    dia, mapa, resumo = escolhas.preparar(n, programa, parque)
    catalogos['mapa'][chave] = mapa
    catalogos['roteiro'][chave] = resumo
    catalogos['inicio'][chave] = dict(opcoes=resumo['opcoes'], planos={
        k: {'titulo': v['titulo']} for k, v in resumo['planos'].items()})
    return chave, dia


def gerar_dias():
    if not (geo and os.path.exists(DTPL)):
        return
    dtpl = io.open(DTPL, encoding='utf-8').read()
    dias_list = djs['dias']
    associar_atividades(dias_list, geo)
    associar_atividades(djs_usj['dias'], geo_usj)
    for n, dia in enumerate(dias_list, 1):
        g = geo.get(dia['data'])
        if not g:
            continue
        # Navegacao dia anterior / proximo dia
        def _step_nav(idx, direcao, completo):
            is_prev = (direcao == 'prev')
            cls_dir = 'prev previous' if is_prev else 'next'
            label = 'Dia anterior' if is_prev else 'Próximo dia'
            chev = '<svg class="ic day-step-chevron" aria-hidden="true"><use href="#i-seta%s"/></svg>' % ('-e' if is_prev else '')
            if idx < 0 or idx >= len(dias_list):
                if not completo:
                    return '<span></span>'
                sub = 'Início da viagem' if is_prev else 'Fim da viagem'
                return (
                    f'<span class="day-step {cls_dir} nav-disabled" aria-disabled="true">'
                    f'<span><small>{label}</small><strong>{sub}</strong></span>{chev}'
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
            cid_nome = CIDADE_NOMES[alvo_dia['cidade']]
            tit_esc = html_esc(tit, quote=True)
            rel = 'prev' if is_prev else 'next'
            alternativo = ''
            if alvo_data in otimizacao.DIAS_UNIVERSAL:
                tit_usj = html_esc(geo_usj[alvo_data]['titulo'], quote=True)
                alternativo = f' data-titulo-usj="{tit_usj}" data-titulo-normal="{tit_esc}"'
            return (
                f'<a class="day-step {cls_dir}" rel="{rel}" href="{url}" title="{label}: {tit_esc}"{alternativo}>'
                f'<span><small>{label if completo else html_esc(cid_nome)}</small>'
                f'<strong>{dm + ", " + tit_esc if completo else dm}</strong></span>{chev}'
                f'</a>'
            )

        topo_nav = (
            _step_nav(n - 2, 'prev', False)
            + '<a class="day-atual" href="roteiro.html#dia%d">Dia %d de %d</a>' % (n, n, len(dias_list))
            + _step_nav(n, 'next', False)
        )
        fim_dia_nav = (
            '<nav class="day-pagination day-pagination-bottom" aria-label="Dia anterior e próximo dia">'
            + _step_nav(n - 2, 'prev', True) + _step_nav(n, 'next', True) + '</nav>'
        )

        principal = dados_dia(dia, geo, fpar, compras)
        opcoes = dict([planos_dia(n, principal)])
        parque = {}
        if dia['data'] in otimizacao.DIAS_UNIVERSAL:
            parque = dados_dia(djs_usj['dias'][n - 1], geo_usj, fpar_usj, compras_usj)
            opcoes.update([planos_dia(n, parque, True)])
        nav_sidebar, nav_mobile = render_nav('roteiro')
        topbar_html = render_topbar('roteiro', f'Dia {n}')

        pag = (dtpl.replace('__TITULO__', g['titulo'])
                   .replace('__CIDADE__', dia['cidade'])
                   .replace('__CIDADE_NOME__', CIDADE_NOMES[dia['cidade']])
                   .replace('__CIDADE_SLUG__', CIDADE_SLUG[dia['cidade']])
                   .replace('__NDIA__', str(n))
                   .replace('__TOTAL_DIAS__', str(len(dias_list)))
                   .replace('<!-- __NAV_SIDEBAR__ -->', nav_sidebar)
                   .replace('<!-- __TOPBAR__ -->', topbar_html)
                   .replace('<!-- __NAV_MOBILE__ -->', nav_mobile)
                   .replace('__TOPO_NAV__', topo_nav)
                   .replace('__FIM_DIA_NAV__', fim_dia_nav)
                   .replace('__SELETOR_OSAKA__', '<div id="plano-osaka" data-plano-osaka></div>' if parque else '')
                   .replace('__DIA__', embutir(principal['dia']))
                   .replace('__GEO__', embutir(principal['geo']))
                   .replace('__FOTOS__', embutir(principal['fotos']))
                   .replace('__ESCOLHAS__', embutir(podar(opcoes)))
                   .replace('__UNIVERSAL__', embutir(parque)))
        head = ('<meta name="description" content="Mapa do dia %d da viagem ao Japão: %s.">\n%s'
                % (n, html_esc(g['titulo'], quote=True), aparelho.mapas_no_head()))
        alvo = os.path.join(BASE, 'dia-%02d.html' % n)
        _html = _travar(montar(pag, head), 'dia-%02d.html' % n)
        io.open(alvo, 'w', encoding='utf-8', newline='\n').write(_html)
        mapeados.append(n)
        print('OK  dia-%02d.html  %s bytes' % (n, os.path.getsize(alvo)))


gerar_dias()


blocos, creditos_pagina, checklist = paginas.blocos(
    djs, geo_bruto, fpar, creditos_fotos, montar_etapas(), compras)
blocos_usj, creditos_usj, checklist_usj = paginas.blocos(
    djs_usj, geo_usj_bruto, fpar_usj, creditos_fotos, montar_etapas(), compras_usj, universal=True)
app = aparelho.blocos()
# Ao importar o checklist, preserve as reservas de ambas as versões.
chaves = list(dict.fromkeys(checklist['chaves'] + checklist_usj['chaves']))
checklist['chaves'] = checklist_usj['chaves'] = chaves
blocos.update(app)
blocos_usj.update(app)
creditos_pagina['mapa'] = creditos_usj['mapa'] = (
    'O autor e a licença aparecem no balão de cada parada e na página do dia.')


def obter_dados_pagina(pid, djs, geo, fpar, checklist):
    """Cada página leva só os dados que o próprio script lê."""
    if pid == 'inicio':
        return {'legado': checklist['legado'],
                'dias': [{'data': d['data'], 'titulo': geo[d['data']]['titulo'], 'url': 'dia-%02d.html' % n}
                         for n, d in enumerate(djs['dias'], 1)]}
    if pid in ('roteiro', 'ingressos'):
        return {'legado': checklist['legado']}
    if pid == 'preparacao':
        return checklist
    if pid == 'mapa':
        return viagem.dados(djs, geo, fpar, montar_etapas())
    return {}


def so_desta(pid, html):
    """Tira do template os trechos marcados com SO:outra-pagina, como o mapa da viagem."""
    return re.sub(r'(?:/\*|//) SO:(\w+)(?: \*/)?\n([\s\S]*?)(?:/\*|//) /SO:\1(?: \*/)?\n',
                  lambda m: m.group(2) if m.group(1) == pid else '', html)


usados = {'ingConferido'}


def preencher(html, fonte):
    """Troca {{nome}} pelo bloco pronto; um nome desconhecido para a geração."""
    def um(m):
        if m.group(1) not in fonte:
            raise SystemExit('template.html pede o bloco {{%s}}, que o paginas.py não monta' % m.group(1))
        usados.add(m.group(1))
        return fonte[m.group(1)]
    return re.sub(r'\{\{(\w+)\}\}', um, html)


assert '__DADOS__' in tpl, 'template.html perdeu o marcador __DADOS__'
secoes, secoes_usj = {}, {}
for m in re.finditer(r'<!-- SECAO:(\w+) -->([\s\S]*?)<!-- /SECAO:\1 -->', tpl):
    secoes[m.group(1)] = preencher(m.group(2).strip(), blocos)
    secoes_usj[m.group(1)] = preencher(m.group(2).strip(), blocos_usj)


def programas(pid):
    """O mapa usa só os dois dias que mudam. As demais páginas recebem
    o HTML alternativo apenas se algum texto, cartão ou total mudar."""
    principal = obter_dados_pagina(pid, djs, geo, fpar, checklist)
    alternativa = obter_dados_pagina(pid, djs_usj, geo_usj, fpar_usj, checklist_usj)
    parque = {k: v for k, v in alternativa.items() if v != principal.get(k)}
    if 'dias' in alternativa:
        parque['dias'] = [d for d in alternativa['dias'] if d['data'] in otimizacao.DIAS_UNIVERSAL]
    if secoes[pid] != secoes_usj[pid]:
        parque['main'] = re.search(r'<main\b.*?</main>', secoes_usj[pid], re.S)[0]
    if creditos_usj.get(pid) != creditos_pagina.get(pid):
        parque['creditos'] = creditos_usj[pid]
    return embutir(principal), embutir(parque)

for p in PAGINAS:
    assert p['id'] in secoes, f'Seção {p["id"]} não encontrada em template.html'
sobrou = sorted(set(blocos) - usados)
if sobrou:
    print('aviso: blocos montados e não usados no template: ' + ', '.join(sobrou))

shell = re.sub(r'<!-- SECOES_INICIO -->[\s\S]*?<!-- SECOES_FIM -->', '__CONTEUDO__', tpl)

for arquivo, bilhetes in [('ingressos.ics', compras), ('ingressos-universal.ics', compras_usj)]:
    ics = os.path.join(BASE, arquivo)
    io.open(ics, 'w', encoding='utf-8', newline='').write(ingressos.agenda(bilhetes))
    print('OK  %-15s %s bytes' % (arquivo, f'{os.path.getsize(ics):,}'.replace(',', '.')))
avisos.escrever(compras, _travar)

feitas = ['dia-%02d.html' % n for n in mapeados]
for pag in PAGINAS:
    principal, parque = programas(pag['id'])
    nav_sidebar, nav_mobile = render_nav(pag['id'])
    topbar_html = '' if pag['id'] == 'inicio' else render_topbar(pag['id'], larga=pag['id'] == 'mapa')
    cred = creditos_pagina.get(pag['id'], '')
    if cred:
        cred = '<details data-print-ignore="true"><summary>Créditos das fotos</summary><p>%s</p></details>' % cred
    pag_tpl = (so_desta(pag['id'], shell).replace('__CONTEUDO__', secoes[pag['id']])
                    .replace('__ESCOLHAS__', embutir(podar(catalogos.get(pag['id'], {}))))
                    .replace('__TITULO__', pag['titulo'])
                    .replace('__CREDITOS__', cred)
                    .replace('__CONFERIDO__', blocos['ingConferido'])
                    .replace('<!-- __NAV_SIDEBAR__ -->', nav_sidebar)
                    .replace('<!-- __TOPBAR__ -->', topbar_html)
                    .replace('<!-- __NAV_MOBILE__ -->', nav_mobile)
                    .replace('__DADOS__', principal)
                    .replace('__UNIVERSAL__', parque))
    head = (f'<meta name="description" content="{pag["desc"]}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{pag["titulo"]}">\n'
            f'<meta property="og:description" content="{pag["desc"]}">\n'
            f'<meta property="og:locale" content="pt_BR">')
    # as demais paginas gerais nao abrem mapa de rua
    if pag['id'] == 'mapa':
        head += '\n' + aparelho.mapas_no_head()
    if pag['id'] == 'inicio':
        head += '\n' + aparelho.convite_dos_avisos()
    body_cls = 'has-hero' if pag['id'] == 'inicio' else ''
    alvo = os.path.join(BASE, pag['arquivo'])
    _html = _travar(montar(pag_tpl, head, body_cls), pag['arquivo'])
    if pag['id'] == 'app':
        _html = aparelho.tamanhos(_html, feitas)
    io.open(alvo, 'w', encoding='utf-8', newline='\n').write(_html)
    feitas.append(pag['arquivo'])
    print('OK  %-15s %s bytes' % (pag['arquivo'], f'{os.path.getsize(alvo):,}'.replace(',', '.')))

aparelho.escrever(sorted(feitas))
