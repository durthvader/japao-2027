# -*- coding: utf-8 -*-
"""O que o app guarda no celular: as páginas, as fotos e os mapas.

O gerar_site.py chama escrever() no fim, para gravar o app/arquivos.json com o tamanho e a
soma de verificação de cada arquivo. O sw.js baixa o que está nessa lista e compara as somas
para saber o que mudou. Os recortes do mapa vêm do mapas.py, que roda à parte.
"""
import hashlib
import io
import json
import os
import re
from html import escape as e

BASE = os.path.dirname(os.path.abspath(__file__))
LISTA = 'app/arquivos.json'
MAPAS = 'app/mapas/mapas.json'
TEXTO = ('.html', '.js', '.css', '.json', '.txt', '.webmanifest')

# o que uma página com mapa carrega, na ordem em que o core/shared.js pede
LIBS = ['app/lib/leaflet.css', 'app/lib/leaflet.js', 'app/lib/pmtiles.js',
        'app/lib/protomaps-leaflet.js', 'app/mapa.js']
FIXOS = ['ingressos.ics', 'ingressos-universal.ics', 'manifest.webmanifest', 'app/app.js', 'app/avisos.js', 'app/avisos.json',
         'app/icones/icone-192.png', 'app/icones/selo-96.png', 'app/lib/LICENCAS.txt'] + LIBS

DESCRICAO = {
    'geral': ('Mapa do Japão', 'Estradas, linhas de trem e cidades, para ver os trajetos longos.'),
    'osaka': ('Ruas de Osaka', 'As paradas da cidade e o aeroporto de Kansai.'),
    'kyoto': ('Ruas de Kyoto', 'Do centro a Arashiyama e Fushimi Inari.'),
    'fuji': ('Ruas de Kawaguchiko', 'O lago, a pagoda Chureito e a estação de Mishima.'),
    'tokyo': ('Ruas de Tóquio', 'As paradas da cidade e a DisneySea.'),
}


def ler(arq):
    """Os bytes que o GitHub Pages entrega: o Git publica os textos com fim de linha LF."""
    dados = io.open(os.path.join(BASE, arq), 'rb').read()
    return dados.replace(b'\r\n', b'\n') if arq.endswith(TEXTO) else dados


def soma(arq):
    return hashlib.sha256(ler(arq)).hexdigest()[:12]


def _mapas():
    if not os.path.exists(os.path.join(BASE, MAPAS)):
        raise SystemExit('Faltam os recortes do mapa em app/mapas/. Rode: python mapas.py AAAAMMDD')
    return json.loads(ler(MAPAS).decode('utf-8'))


def no_head():
    """Links do app no <head> de todas as páginas."""
    return ('<link rel="manifest" href="manifest.webmanifest">\n'
            '<link rel="apple-touch-icon" href="app/icones/icone-apple-180.png">\n'
            '<meta name="apple-mobile-web-app-title" content="Japão 2027">\n'
            '<script defer src="app/app.js?v=%s"></script>\n'
            '<script defer src="app/avisos.js?v=%s"></script>' % (soma('app/app.js'), soma('app/avisos.js')))


def convite_dos_avisos():
    """Só na página inicial: decide, antes de a página aparecer, se o app oferece os avisos."""
    return ('<script>try{if((navigator.standalone===true||matchMedia("(display-mode: standalone)").matches)&&"PushManager"in window'
            '&&Notification.permission!=="denied"&&!localStorage.getItem("jp27_avisos")&&!localStorage.getItem("jp27_avisos_convite"))'
            'document.documentElement.classList.add("convite-avisos")}catch(e){}</script>')


def mapas_no_head():
    """Só nas páginas com mapa: quais recortes existem e a versão de cada biblioteca."""
    m = _mapas()
    return '<script>window.JP27_MAPAS=%s;</script>' % json.dumps(
        {'mapas': m['mapas'], 'libs': {arq: soma(arq) for arq in LIBS}},
        ensure_ascii=False, separators=(',', ':'))


def mb(n):
    """1 MB = 1.000.000 bytes, como os celulares mostram."""
    return str(round(n / 1e6)) if n >= 9.95e6 else ('%.1f' % (n / 1e6)).replace('.', ',')


def blocos():
    """{{appLista}} e {{appMapasDe}}, da página app.html."""
    m = _mapas()
    linhas = [('paginas', 'Páginas', 'Os 18 dias, os ingressos, as reservas, os guias e o checklist.', '__MB_PAGINAS__'),
              ('fotos', 'Fotos', 'Das paradas, das alternativas e das etapas.', '__MB_FOTOS__')]
    linhas += [('app/mapas/' + x['arquivo'],) + DESCRICAO[x['id']] + (mb(x['bytes']),) for x in m['mapas']]
    a, me, d = m['dados'].split('-')
    return {
        'appLista': '<ul class="app-lista">%s</ul>' % ''.join(
            '<li data-app-parte="%s"><span><strong>%s</strong><small>%s</small></span>'
            '<span class="app-tam">%s MB<small class="app-estado"></small></span></li>' % (arq, e(nome), e(texto), tam)
            for arq, nome, texto, tam in linhas),
        'appMapasDe': '%s/%s/%s' % (d, me, a),
    }


def _fotos(paginas):
    """As fotos que alguma página mostra. As que sobram em fotos/ ficam fora do download."""
    usadas = set()
    for arq in paginas:
        html = ler(arq).decode('utf-8')
        usadas.update(re.findall(r'fotos/[\w./-]+\.(?:webp|jpg|png)', html))
        usadas.update('fotos/' + x for x in re.findall(r'"arq": ?"([^"]+)"', html))
    faltam = [f for f in usadas if not os.path.exists(os.path.join(BASE, f))]
    if faltam:
        raise SystemExit('As páginas pedem fotos que não existem: ' + ', '.join(sorted(faltam)))
    return sorted(usadas)


def tamanhos(html, paginas):
    """Escreve no app.html quanto cada parte ocupa. Ele é a última página a ser gerada."""
    pag = sum(len(ler(a)) for a in paginas + FIXOS) + len(html.encode('utf-8'))
    fot = sum(len(ler(a)) for a in _fotos(paginas))
    map_ = sum(x['bytes'] for x in _mapas()['mapas'])
    return (html.replace('__MB_PAGINAS__', mb(pag)).replace('__MB_FOTOS__', mb(fot))
                .replace('__MB_TOTAL__', mb(pag + fot + map_)))


def escrever(paginas):
    """Grava o app/arquivos.json: [caminho, soma, bytes] por arquivo, em três grupos."""
    m = _mapas()
    for x in m['mapas']:
        if soma('app/mapas/' + x['arquivo']) != x['versao']:
            raise SystemExit('O recorte %s mudou fora do mapas.py. Rode o mapas.py de novo.' % x['arquivo'])
    item = lambda arq: [arq, soma(arq), len(ler(arq))]
    lista = {
        'paginas': [item(a) for a in paginas + FIXOS],
        'fotos': [item(a) for a in _fotos(paginas)],
        'mapas': [item('app/mapas/' + x['arquivo']) for x in m['mapas']],
    }
    linhas = ',\n'.join('"%s": [\n%s\n]' % (g, ',\n'.join(json.dumps(i, ensure_ascii=False) for i in itens))
                        for g, itens in lista.items())
    io.open(os.path.join(BASE, LISTA), 'w', encoding='utf-8', newline='\n').write('{\n%s\n}\n' % linhas)
    total = {g: sum(i[2] for i in itens) for g, itens in lista.items()}
    print('OK  %-15s páginas %s MB, fotos %s MB, mapas %s MB, total %s MB' % (
        'arquivos.json', mb(total['paginas']), mb(total['fotos']), mb(total['mapas']), mb(sum(total.values()))))
