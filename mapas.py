# -*- coding: utf-8 -*-
"""Recorta o OpenStreetMap em volta das paradas e grava os mapas que abrem sem internet.

Uso:  pip install pmtiles
      python gerar_site.py --usar-extrato-existente   (as paradas saem das paginas dos dias)
      python mapas.py [AAAAMMDD]
      python gerar_site.py --usar-extrato-existente   (atualiza a lista de arquivos do app)

Produz, dentro de app/mapas/:
  geral.pmtiles    Japao inteiro, das ilhas ate a escala de provincia
  osaka.pmtiles    Osaka e o aeroporto de Kansai, ate a escala de rua
  kyoto.pmtiles    Kyoto e Arashiyama
  fuji.pmtiles     Mishima, Kawaguchiko e Fujiyoshida
  tokyo.pmtiles    Toquio e Maihama
  mapas.json       data dos dados e tamanho de cada arquivo

Os dados sao do OpenStreetMap (licenca ODbL, credito obrigatorio), no recorte diario que o
Protomaps publica em https://build.protomaps.com. O script le so os blocos necessarios, tira
o que o mapa nao desenha (restaurantes, numeros de casa, semaforos) e troca os nomes das
camadas pelos que estao em app/mapa.js. Os blocos baixados ficam numa pasta temporaria, para
que um ajuste de filtro nao baixe tudo de novo.

O alcance de cada nivel esta em ALCANCE: quanto mais perto, menor o raio em volta das paradas.
Fora dele o mapa amplia o nivel anterior, entao nunca aparece um buraco.
"""
import collections, concurrent.futures, glob, gzip, hashlib, json, math, os, re, struct, sys
import tempfile, time, unicodedata, urllib.error, urllib.request

try:
    from pmtiles.tile import (Compression, TileType, deserialize_directory, deserialize_header,
                              find_tile, zxy_to_tileid)
    from pmtiles.writer import Writer
except ImportError:
    sys.exit('Falta a biblioteca dos mapas. Rode: pip install pmtiles')

BASE = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(BASE, 'app', 'mapas')
FONTE = 'https://build.protomaps.com/%s.pmtiles'
UA = {'User-Agent': 'map-extract/1.0'}

# raio em metros, em volta de cada parada, que cada nivel cobre
ALCANCE = {15: 1500, 14: 3000, 13: 6000, 12: 12000, 11: 25000, 10: 40000, 9: 80000, 8: 180000}
# niveis abertos, por area (sul, norte, oeste, leste)
AREA = {4: (8, 60, 95, 170), 5: (18, 55, 105, 165), 6: (26, 47, 122, 150), 7: (30, 42, 128, 144)}
GERAL_ATE = 10

REGIOES = [('osaka', 'Osaka e Kansai'), ('kyoto', 'Kyoto'),
           ('fuji', 'Kawaguchiko e Mishima'), ('tokyo', 'Tóquio')]


# ------------------------------------------------------------------ paradas
def paradas():
    """Coordenadas de todas as paradas e alternativas, lidas das paginas geradas."""
    pts = set()
    for f in sorted(glob.glob(os.path.join(BASE, 'dia-[0-9][0-9].html'))):
        with open(f, encoding='utf-8') as h:
            html = h.read()
            m = re.search(r'const GEO\s*=\s*(\{.*?\});?\s*\n', html)
        if not m:
            sys.exit('%s nao tem o bloco GEO' % os.path.basename(f))
        programas = [json.loads(m.group(1))]
        escolhas = re.search(r'const ESCOLHAS\s*=\s*(\{.*?\});?\s*\n', html)
        if escolhas:
            for catalogo in json.loads(escolhas.group(1)).values():
                pts.update((p['lat'], p['lng']) for p in catalogo['banco']
                           if isinstance(p, dict) and 'lat' in p and 'lng' in p)
        parque = re.search(r'const UNIVERSAL\s*=\s*(\{.*?\});?\s*\n', html)
        if parque:
            programa = json.loads(parque.group(1))
            if 'geo' in programa:
                programas.append(programa['geo'])
        for geo in programas:
            pts |= {(p['lat'], p['lng']) for p in geo['paradas']}
            pts |= {(a['ponto']['lat'], a['ponto']['lng'])
                    for a in geo.get('alternativas') or [] if a.get('ponto')}
    return pts


def regiao(lat, lng):
    if lat < 34.9 and lng < 135.7:
        return 'osaka'
    if lat < 35.2 and lng < 136.5:
        return 'kyoto'
    return 'tokyo' if lng > 139.3 else 'fuji'


# ------------------------------------------------------------------ blocos
def fracao(lat, lng, z):
    n = 2 ** z
    return ((lng + 180) / 360 * n,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)


def em_volta(lat, lng, z, raio):
    """Blocos do nivel z tocados por um circulo, com a distancia ao centro."""
    lado = 40075016.686 * math.cos(math.radians(lat)) / 2 ** z
    fx, fy = fracao(lat, lng, z)
    k = raio / lado
    for x in range(int(fx - k), int(fx + k) + 1):
        for y in range(int(fy - k), int(fy + k) + 1):
            d = math.hypot(max(x - fx, 0, fx - x - 1), max(y - fy, 0, fy - y - 1))
            if d <= k:
                yield (z, x, y), d * lado


def plano(pts):
    """Diz em que arquivo cada bloco entra."""
    destino, perto = {}, {}
    for z, raio in ALCANCE.items():
        for lat, lng in pts:
            for b, d in em_volta(lat, lng, z, raio):
                if d < perto.get(b, 1e12):
                    perto[b] = d
                    destino[b] = 'geral' if z <= GERAL_ATE else regiao(lat, lng)
    for z, (sul, norte, oeste, leste) in AREA.items():
        x0, y0 = fracao(norte, oeste, z)
        x1, y1 = fracao(sul, leste, z)
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                destino[(z, x, y)] = 'geral'
    return destino


# ------------------------------------------------------------------ download
def faixa(url, ini, n):
    for tentativa in range(5):
        try:
            pedido = urllib.request.Request(
                url, headers=dict(UA, Range='bytes=%d-%d' % (ini, ini + n - 1)))
            with urllib.request.urlopen(pedido, timeout=90) as r:
                b = r.read()
            if len(b) == n:
                return b
            erro = IOError('vieram %d de %d bytes' % (len(b), n))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            erro = e
        except Exception as e:
            erro = e
        time.sleep(1.5 * (tentativa + 1))
    raise erro


def achar_fonte(data):
    """O arquivo do dia sai no fim do dia: sem data, usa o mais recente que existir."""
    dias = [data] if data else [time.strftime('%Y%m%d', time.gmtime(time.time() - 86400 * i))
                                for i in range(7)]
    for d in dias:
        try:
            faixa(FONTE % d, 0, 127)
            return d
        except urllib.error.HTTPError:
            continue
    sys.exit('Nenhum recorte do Protomaps em %s. Informe a data: python mapas.py AAAAMMDD'
             % ', '.join(dias))


def baixar(data, blocos, pasta):
    """Baixa o que falta. Pedidos vizinhos viram um so, para poupar o servidor."""
    os.makedirs(pasta, exist_ok=True)
    arq = lambda b: os.path.join(pasta, '%d_%d_%d.mvt.gz' % b)
    faltam = [b for b in blocos if not os.path.exists(arq(b))]
    if not faltam:
        return arq
    url = FONTE % data
    h = deserialize_header(faixa(url, 0, 127))
    raiz = deserialize_directory(faixa(url, h['root_offset'], h['root_length']))
    folhas, fila = {}, []
    for b in faltam:
        dirs, achado = raiz, None
        while True:
            e = find_tile(dirs, zxy_to_tileid(*b))
            if not e:
                break
            if e.run_length:
                achado = e
                break
            if e.offset not in folhas:
                folhas[e.offset] = deserialize_directory(
                    faixa(url, h['leaf_directory_offset'] + e.offset, e.length))
            dirs = folhas[e.offset]
        if achado:
            fila.append((h['tile_data_offset'] + achado.offset, achado.length, b))
        else:
            open(arq(b), 'wb').close()
    fila.sort()
    grupos = []
    for ini, n, b in fila:
        g = grupos[-1] if grupos else None
        if g and ini - g[1] < 200000 and ini + n - g[0] < 6000000:
            g[1] = max(g[1], ini + n)
            g[2].append((ini, n, b))
        else:
            grupos.append([ini, ini + n, [(ini, n, b)]])

    def um(g):
        d = faixa(url, g[0], g[1] - g[0])
        for ini, n, b in g[2]:
            with open(arq(b), 'wb') as f:
                f.write(d[ini - g[0]:ini - g[0] + n])
        return len(d)

    total = 0
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for n in ex.map(um, grupos):
            total += n
    print('baixados %d blocos, %.1f MB' % (len(fila), total / 1e6))
    return arq


# ------------------------------------------------------------------ leitura do bloco (MVT)
def _var(b, i):
    r = s = 0
    while True:
        c = b[i]
        i += 1
        r |= (c & 127) << s
        if c < 128:
            return r, i
        s += 7


def _campos(b):
    i = 0
    while i < len(b):
        t, i = _var(b, i)
        w = t & 7
        if w == 0:
            v, i = _var(b, i)
        elif w == 2:
            n, i = _var(b, i)
            v = b[i:i + n]
            i += n
        else:
            n = 4 if w == 5 else 8
            v = b[i:i + n]
            i += n
        yield t >> 3, v


def _valor(b):
    for n, v in _campos(b):
        if n == 1:
            return v.decode('utf-8')
        if n == 2:
            return struct.unpack('<f', v)[0]
        if n == 3:
            return struct.unpack('<d', v)[0]
        if n == 6:
            return (v >> 1) ^ -(v & 1)
        return bool(v) if n == 7 else v


def ler(b):
    """{camada: [(propriedades, tipo, geometria crua)]}"""
    r = {}
    for n, c in _campos(b):
        if n != 3:
            continue
        nome, feicoes, chaves, valores = '', [], [], []
        for n2, v in _campos(c):
            if n2 == 1:
                nome = v.decode()
            elif n2 == 2:
                feicoes.append(v)
            elif n2 == 3:
                chaves.append(v.decode())
            elif n2 == 4:
                valores.append(_valor(v))
        lista = r[nome] = []
        for f in feicoes:
            tags, tipo, geo = [], 0, b''
            for n2, v in _campos(f):
                if n2 == 2:
                    i = 0
                    while i < len(v):
                        t, i = _var(v, i)
                        tags.append(t)
                elif n2 == 3:
                    tipo = v
                elif n2 == 4:
                    geo = v
            lista.append(({chaves[tags[i]]: valores[tags[i + 1]]
                           for i in range(0, len(tags), 2)}, tipo, geo))
    return r


# ------------------------------------------------------------------ escrita do bloco
def _wvar(n):
    o = bytearray()
    while n > 127:
        o.append(n & 127 | 128)
        n >>= 7
    o.append(n)
    return bytes(o)


def _bloco(campo, dados):
    return _wvar(campo << 3 | 2) + _wvar(len(dados)) + dados


def escrever(camadas, extensao):
    """camadas: {nome: [(propriedades, tipo, geometria)]}, na ordem de desenho."""
    saida = b''
    for nome, feicoes in camadas.items():
        if not feicoes:
            continue
        chaves, valores, corpo = {}, {}, b''
        for props, tipo, geo in feicoes:
            tags = b''
            for k, v in props.items():
                tags += _wvar(chaves.setdefault(k, len(chaves)))
                tags += _wvar(valores.setdefault(v, len(valores)))
            f = (_bloco(2, tags) if tags else b'') + b'\x18' + _wvar(tipo) + _bloco(4, geo)
            corpo += _bloco(2, f)
        corpo = _bloco(1, nome.encode()) + corpo
        corpo += b''.join(_bloco(3, k.encode()) for k in chaves)
        corpo += b''.join(_bloco(4, _bloco(1, v.encode()) if isinstance(v, str)
                                 else b'\x28' + _wvar(v)) for v in valores)
        corpo += b'\x28' + _wvar(extensao) + b'\x78\x02'
        saida += _bloco(3, corpo)
    return saida


def simplificar(pts, tolerancia):
    """Douglas-Peucker: tira os pontos que mudam o contorno menos que a tolerancia."""
    if len(pts) < 3 or tolerancia <= 0:
        return pts
    fica, pilha, t2 = {0, len(pts) - 1}, [(0, len(pts) - 1)], tolerancia * tolerancia
    while pilha:
        i, j = pilha.pop()
        ax, ay = pts[i]
        dx, dy = pts[j][0] - ax, pts[j][1] - ay
        n2, longe, onde = dx * dx + dy * dy, t2, None
        for k in range(i + 1, j):
            px, py = pts[k][0] - ax, pts[k][1] - ay
            if n2:
                u = (px * dx + py * dy) / n2
                u = 0 if u < 0 else 1 if u > 1 else u
                px, py = px - u * dx, py - u * dy
            d = px * px + py * py
            if d > longe:
                longe, onde = d, k
        if onde:
            fica.add(onde)
            pilha += [(i, onde), (onde, j)]
    return [pts[k] for k in sorted(fica)]


def reduzir(geo, tipo, divisor, minimo=0, tolerancia=0):
    """Passa a geometria para uma grade mais larga e tira os pontos que nao fazem diferenca.

    Um bloco de rua tem 1 km e 4.096 divisoes, 25 cm cada. Metade disso ja passa do que a
    tela mostra e poupa um quarto do arquivo.
    """
    i, cmd, resta = 0, 0, 0
    x = y = 0
    partes = []
    while i < len(geo):
        if not resta:
            v, i = _var(geo, i)
            cmd, resta = v & 7, v >> 3
            if cmd == 7:
                resta = 0
            continue
        dx, i = _var(geo, i)
        dy, i = _var(geo, i)
        x += (dx >> 1) ^ -(dx & 1)
        y += (dy >> 1) ^ -(dy & 1)
        resta -= 1
        p = (int(math.floor(x / divisor + .5)), int(math.floor(y / divisor + .5)))
        if cmd == 1 and (tipo != 1 or not partes):
            partes.append([p])
        elif tipo == 1 or p != partes[-1][-1]:
            partes[-1].append(p)
    if tipo == 3:
        aneis = []
        for a in partes:
            if len(a) > 1 and a[0] == a[-1]:
                a.pop()
            if len(a) < 3:
                continue
            area = sum(a[j - 1][0] * a[j][1] - a[j][0] * a[j - 1][1] for j in range(len(a)))
            if abs(area) / 2 < max(minimo, .5):
                continue
            # o anel e fechado: simplifica as duas metades, para nao perder o contorno
            m = len(a) // 2
            a = simplificar(a[:m + 1], tolerancia)[:-1] + simplificar(a[m:] + a[:1], tolerancia)[:-1]
            if len(a) > 2:
                aneis.append(a)
        partes = aneis
    elif tipo == 2:
        partes = [simplificar(a, tolerancia) for a in partes if len(a) > 1]
    if not partes:
        return b''
    o, cx, cy = bytearray(), 0, 0
    zz = lambda n: _wvar((n << 1) ^ (n >> 63))
    for a in partes:
        n1 = len(a) if tipo == 1 else 1
        o += _wvar(n1 << 3 | 1)
        for j, (px, py) in enumerate(a):
            if j == n1:
                o += _wvar((len(a) - n1) << 3 | 2)
            o += zz(px - cx) + zz(py - cy)
            cx, cy = px, py
        if tipo == 3:
            o += b'\x0f'
    return bytes(o)


# ------------------------------------------------------------------ filtro
def sem_acento_longo(s):
    """O site escreve Osaka e Dotonbori: tira o traco das vogais longas (Ōsaka, Dōtonbori)."""
    s = unicodedata.normalize('NFD', unicodedata.normalize('NFKC', s)).replace('\u0304', '')
    return unicodedata.normalize('NFC', s).strip()


def latino(p):
    n = p.get('name:en') or ''
    if not n and re.match(r'^[\x20-\u024f]+$', p.get('name') or ''):
        n = p['name']
    n = sem_acento_longo(n.split(';')[0])
    return re.sub(r' Ward$', '-ku', n)   # Higashiyama-ku, como nos enderecos do site


def japones(p):
    return (p.get('name:ja') or
            ''.join(p.get(k) or '' for k in ('name', 'name2', 'name3'))).strip()


# grafia do site para o que o OpenStreetMap traz em ingles
NOMES = {'Tokyo': 'Tóquio', 'Seoul': 'Seul', 'Mount Fuji': 'Monte Fuji',
         'Lake Kawaguchi': 'Lago Kawaguchi', 'Pyongyang': 'Pyongyang'}

MATA = {'wood', 'forest', 'scrub'}
PARQUE = {'park', 'garden', 'grass', 'grassland', 'meadow', 'village_green', 'cemetery',
          'recreation_ground', 'playground', 'golf_course', 'nature_reserve', 'national_park',
          'protected_area', 'zoo', 'theme_park', 'allotments', 'orchard', 'pitch'}
PISO = {'pedestrian': 'calcada', 'platform': 'plataforma', 'pier': 'calcada',
        'aerodrome': 'aeroporto', 'beach': 'areia', 'sand': 'areia'}
TRILHO = {'rail': 'trem', 'narrow_gauge': 'trem', 'subway': 'metro', 'light_rail': 'trem',
          'monorail': 'trem', 'tram': 'trem', 'funicular': 'trem'}
VISITA = {'attraction', 'museum', 'aquarium', 'zoo', 'theme_park', 'castle', 'theatre',
          'viewpoint', 'garden', 'mall', 'department_store', 'ruins'}
SERVICO = {'convenience': 'conveniencia', 'pharmacy': 'farmacia', 'chemist': 'farmacia',
           'toilets': 'banheiro', 'elevator': 'elevador', 'luggage_locker': 'armario',
           'hospital': 'hospital'}


def filtrar(z, t):
    """Fica so com o que app/mapa.js desenha. t: bloco lido por ler()."""
    s = collections.OrderedDict((n, []) for n in (
        'terra', 'verde', 'piso', 'agua', 'predios', 'vias', 'trilhos', 'limites',
        'lugares', 'pontos'))
    divisor = 2 if z > 12 else 4
    tolerancia = .6 if z == 15 else 1
    menor = 24 if z == 15 else 80 if z > 10 else 400   # area minima, em divisoes do original

    def por(camada, props, tipo, geo, minimo=0):
        geo = reduzir(geo, tipo, divisor, minimo / divisor ** 2, tolerancia)
        if geo:
            s[camada].append((props, tipo, geo))

    for p, tipo, geo in t.get('earth', []):
        if tipo == 3:
            por('terra', {}, 3, geo, 8)

    for p, tipo, geo in t.get('landuse', []):
        k = p.get('kind')
        if tipo != 3:
            continue
        if k in MATA:
            por('verde', {'t': 'mata'}, 3, geo, menor * 2)
        elif k in PARQUE:
            por('verde', {'t': 'parque'}, 3, geo, menor)
        elif k in PISO and z >= 13:
            por('piso', {'t': PISO[k]}, 3, geo, menor)

    for p, tipo, geo in t.get('water', []):
        k = p.get('kind')
        if k == 'swimming_pool':
            continue
        if tipo == 3:
            por('agua', {}, 3, geo, menor)
        elif tipo == 2 and (k in ('river', 'canal') and z >= 11 or k == 'stream' and z >= 14):
            por('agua', {'t': 'corrego' if k == 'stream' else 'rio'}, 2, geo)
        elif tipo == 1 and p.get('name'):
            mar = k in ('ocean', 'sea', 'bay', 'strait')
            n = NOMES.get(latino(p)) or (p.get('name:pt') if mar else '') or latino(p)
            if n and (mar or k in ('lake', 'river', 'water')):
                por('pontos', {'t': 'mar' if mar else 'agua', 'n': n}, 1, geo)

    if z == 15:
        for p, tipo, geo in t.get('buildings', []):
            if p.get('kind') == 'building' and tipo == 3:
                por('predios', {}, 3, geo, 160)

    for p, tipo, geo in t.get('roads', []):
        k, d = p.get('kind'), p.get('kind_detail')
        if tipo != 2:
            continue
        nome = latino(p) or japones(p)
        if k == 'rail':
            if d not in TRILHO or p.get('service') and z < 15:
                continue
            q = {'t': TRILHO[d]}
            if p.get('is_tunnel'):
                q['s'] = 1
            if p.get('service'):
                q['t'] = 'patio'
            elif nome and z >= 13:
                q['n'] = nome
        elif k == 'highway':
            q = {'t': 'expressa'}
            if p.get('is_tunnel'):
                q['s'] = 1
        elif k == 'major_road':
            if d.startswith('tertiary') and z < 12 or d.startswith('secondary') and z < 11 \
                    or not d.startswith('trunk') and z < 10:
                continue
            q = {'t': 'avenida' if d in ('trunk', 'trunk_link', 'primary', 'primary_link')
                 else 'coletora'}
            if nome and z >= 13:
                q['n'] = nome
        elif k == 'minor_road':
            if z < 13 or d == 'service' and z < 15:
                continue
            q = {'t': 'servico' if d == 'service' else 'rua'}
            if nome and z >= 15 and d != 'service':
                q['n'] = nome
        elif k == 'path':
            if (d in ('sidewalk', 'crossing') or z < 13
                    or z < 15 and d not in ('pedestrian', 'steps', 'path')
                    or z < 14 and d != 'pedestrian'):
                continue
            q = {'t': 'calcadao' if d == 'pedestrian' else 'escada' if d == 'steps' else 'trilha'}
            if nome and z >= 15:
                q['n'] = nome
        elif k == 'ferry' and z >= 10:
            q = {'t': 'balsa'}
        else:
            continue
        por('vias' if k != 'rail' else 'trilhos', q, 2, geo)

    for p, tipo, geo in t.get('boundaries', []):
        if tipo == 2 and p.get('kind') == 'country':
            por('limites', {'t': 'pais'}, 2, geo)

    for p, tipo, geo in t.get('places', []):
        k = p.get('kind')
        n = latino(p)
        if tipo != 1 or not (n or japones(p)):
            continue
        q = {}
        if k == 'country':
            q = {'t': 'pais', 'n': p.get('name:pt') or n}
        elif k == 'locality' and p.get('kind_detail') in ('locality', 'hamlet', 'isolated_dwelling'):
            # lugar sem prefeitura: Dotonbori, Den Den Town, um sitio na encosta
            if z < 13 or not n:
                continue
            q = {'t': 'bairro', 'n': n}
        elif k == 'locality':
            q = {'t': 'cidade', 'n': NOMES.get(n, n) or japones(p),
                 'o': int(p.get('min_zoom') or 0)}
            if int(p.get('population_rank') or 0) >= 10:
                q['g'] = 1
        elif k in ('neighbourhood', 'macrohood') and z >= 12:
            # distrito (Naniwa-ku) e bairro antes; quarteirao (Dotonbori 2-chome) so de perto
            miudo = p.get('kind_detail') == 'neighbourhood'
            if miudo and z < 15:
                continue
            q = {'t': 'quarteirao' if miudo else 'bairro', 'n': n or japones(p)}
        if q.get('n'):
            j = japones(p)
            if j and j != q['n'] and z >= 10:
                q['j'] = j
            por('lugares', q, 1, geo)

    for p, tipo, geo in t.get('pois', []):
        k = p.get('kind')
        n, j = latino(p), japones(p)
        relevo = int(p.get('min_zoom') or 16)   # 13 para o Kiyomizu-dera, 16 para uma capela
        if tipo != 1:
            continue
        if k == 'station' and z >= 11 and (n or j):
            q = {'t': 'estacao', 'n': n or j}
        elif k == 'aerodrome' and z >= 8 and n:
            q = {'t': 'aeroporto', 'n': n}
        elif k == 'peak' and z >= 9 and n and not re.match(r'P\.? ?\d', n):   # "P.1234": só a altitude
            q = {'t': 'pico', 'n': NOMES.get(n, n)}
        elif z >= 13 and k == 'park' and (n or j):
            q = {'t': 'parque', 'n': n or j, 'o': relevo}
        elif z >= 13 and k in VISITA and n and not (k == 'theatre' and relevo > 14):
            q = {'t': 'visita', 'n': n, 'o': relevo}
        elif z >= 13 and k == 'place_of_worship' and n:
            q = {'t': 'templo', 'n': n, 'o': relevo}
        elif z == 15 and k in SERVICO:
            q = {'t': SERVICO[k]}
            if q['t'] in ('conveniencia', 'hospital') and (n or j):
                q['n'] = n or j
        else:
            continue
        if q['t'] in ('estacao', 'visita', 'templo', 'parque') and j and j != q['n']:
            q['j'] = j
        por('pontos', q, 1, geo)

    return escrever(s, 4096 // divisor)


# ------------------------------------------------------------------ gravacao
def gravar(caminho, blocos, metadados, limites):
    with open(caminho, 'wb') as f:
        w = Writer(f)
        for tid, dados in sorted(blocos):
            w.write_tile(tid, dados)
        oeste, sul, leste, norte = limites
        e7 = lambda n: int(n * 1e7)
        w.finalize({
            'version': 3, 'tile_type': TileType.MVT, 'tile_compression': Compression.GZIP,
            'min_lon_e7': e7(oeste), 'min_lat_e7': e7(sul),
            'max_lon_e7': e7(leste), 'max_lat_e7': e7(norte), 'center_zoom': 10,
            'center_lon_e7': e7((oeste + leste) / 2), 'center_lat_e7': e7((sul + norte) / 2),
        }, metadados)
    return os.path.getsize(caminho)


def canto(z, x, y):
    n = 2 ** z
    return (math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n)))), x / n * 360 - 180)


def main():
    pts = paradas()
    destino = plano(pts)
    data = achar_fonte(sys.argv[1] if len(sys.argv) > 1 else None)
    pasta = os.path.join(tempfile.gettempdir(), 'japao-2027-mapas', data)
    print('%d paradas, %d blocos, dados de %s' % (len(pts), len(destino), data))
    arq = baixar(data, sorted(destino), pasta)

    os.makedirs(DEST, exist_ok=True)
    saida, pesos = collections.defaultdict(list), collections.Counter()
    for b, nome in sorted(destino.items()):
        with open(arq(b), 'rb') as f:
            cru = f.read()
        if not cru:
            continue
        dados = filtrar(b[0], ler(gzip.decompress(cru)))
        if dados:
            z = gzip.compress(dados, 9, mtime=0)
            saida[nome].append((zxy_to_tileid(*b), z, b))
            pesos[(nome, b[0])] += len(z)

    lista = []
    for nome, titulo in [('geral', 'Japão inteiro')] + REGIOES:
        blocos = saida[nome]
        cantos = [canto(z, x + i, y + i) for _, _, (z, x, y) in blocos for i in (0, 1)]
        lim = (min(c[1] for c in cantos), min(c[0] for c in cantos),
               max(c[1] for c in cantos), max(c[0] for c in cantos))
        n = gravar(os.path.join(DEST, nome + '.pmtiles'), [(t, d) for t, d, _ in blocos],
                   {'name': titulo, 'attribution': '© OpenStreetMap', 'license': 'ODbL 1.0',
                    'source': FONTE % data}, lim)
        niveis = [z for (m, z) in pesos if m == nome]
        with open(os.path.join(DEST, nome + '.pmtiles'), 'rb') as f:
            versao = hashlib.sha256(f.read()).hexdigest()[:12]
        lista.append({'id': nome, 'nome': titulo, 'arquivo': nome + '.pmtiles', 'versao': versao,
                      'bytes': n, 'de': min(niveis), 'ate': max(niveis),
                      'area': [round(c, 4) for c in lim]})
        print('  %-7s %5.2f MB  %4d blocos  %s' % (nome, n / 1e6, len(blocos), '  '.join(
            'z%d %.2f' % (z, pesos[(nome, z)] / 1e6) for z in sorted(niveis))))
    with open(os.path.join(DEST, 'mapas.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'dados': '%s-%s-%s' % (data[:4], data[4:6], data[6:]), 'mapas': lista}, f,
                  ensure_ascii=False, indent=1)
        f.write('\n')
    print('total %.2f MB' % (sum(m['bytes'] for m in lista) / 1e6))


if __name__ == '__main__':
    main()
