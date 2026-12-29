"""Monta cada sequência de paradas uma vez, na geração, para uso também sem rede."""
import copy
import itertools
import json
import re
from functools import lru_cache
from pathlib import Path

import ajustes
import otimizacao
import viagem
import paginas


def minutos(h):
    a, b = h.split(':')
    return int(a) * 60 + int(b)


def duracao(ini, fim):
    h, m = divmod(minutos(fim) - minutos(ini), 60)
    return ('%dh' % h + ('%02d' % m if m else '')) if h else '%d min' % m


@lru_cache(maxsize=1)
def acervo():
    pasta = Path(__file__).parent / 'fotos'
    fotos = json.loads((pasta / 'paradas.json').read_text(encoding='utf8'))
    tab = json.loads((pasta / 'cartoes.json').read_text(encoding='utf8'))
    return {Path(f['arq']).stem: dict(f, luz=tab['acervo'].get(k, {}).get(
        'luz', tab['luz'].get(f['arq'], 'dia'))) for k, f in fotos.items()}


class Rota:
    """Cada modificação opera no programa do dia, sem alterar a versão de origem."""
    def __init__(self, origem):
        self.d = copy.deepcopy(origem['dia'])
        self.g = copy.deepcopy(origem['geo'])
        self.f = dict(origem['fotos'])
        self.atividades = {p['id']: self.d['atividades'][p['ai']]
                           for p in self.g['paradas'] if p.get('ai') is not None}

    def p(self, pid):
        return next(p for p in self.g['paradas'] if p['id'] == pid)

    def tem(self, pid):
        return any(p['id'] == pid for p in self.g['paradas'])

    def a(self, pid):
        return self.atividades[pid]

    def hora(self, pid, ini, fim=None):
        p = self.p(pid)
        p['hora'] = ini
        if fim:
            p['fim'] = fim
        if p.get('fim') and pid in self.atividades:
            self.a(pid)['duracao'] = duracao(ini, p['fim'])

    def trecho(self, de, para, novas, pernas):
        """Substitui o caminho entre duas paradas, preservando as pontas.
        Uma estação pode aparecer mais de uma vez no percurso."""
        ps, ls = self.g['paradas'], self.g['pernas']
        ids = [p['id'] for p in ps]
        i = ids.index(de)
        j = ids.index(para, i+1)
        inicio = next(n for n, l in enumerate(ls) if l['de'] == de)
        fim = next(n for n, l in enumerate(ls) if n >= inicio and l['para'] == para)
        if not pernas or pernas[0]['de'] != de or pernas[-1]['para'] != para:
            raise ValueError('Confira as pontas do trecho %s → %s' % (de, para))
        ps[i+1:j] = novas
        ls[inicio:fim+1] = pernas

    def visita(self, pid, alt, nome, inicio, fim, tipo='passeio', obs='', area='',
               ingresso=0, horario='—', bebe='—', terreno='—', ponto=None, foto=None):
        x = self.g['alternativas'][alt] if alt is not None else {}
        ponto = ponto or x['ponto']
        p = dict(id=pid, ativ=nome, hora=inicio, fim=fim, tipo=tipo,
                 lat=ponto['lat'], lng=ponto['lng'], gmaps=ponto.get('gmaps') or nome)
        chave = foto or ('alt%d' % alt)
        self.f[pid] = self.f.get(chave) or acervo()[chave.removesuffix('.webp')]
        for campo in ('foco', 'fotonota', 'links'):
            if x.get(campo):
                p[campo] = x[campo]
        self.atividades[pid] = dict(nome=nome, periodo='Manhã' if inicio < '12:00' else 'Tarde'
            if inicio < '18:00' else 'Noite', area=area, obs=obs or x.get('texto', ''),
            horario=horario, terreno=terreno, ingresso=ingresso, bebe=bebe, duracao=duracao(inicio, fim))
        return p

    @staticmethod
    def estacao(pid, nome, lat, lng):
        return dict(id=pid, nome=nome, lat=lat, lng=lng, tipo='estacao', gmaps=nome)

    @staticmethod
    def pe(de, para, km, min, desc=''):
        return dict(de=de, para=para, modo='pe', km=km, min=min, custo=0, desc=desc)

    @staticmethod
    def trem(de, para, km, min, custo, linha, desc=''):
        return dict(de=de, para=para, modo='trem', km=km, min=min, custo=custo,
                    linha=linha, desc=desc, cor='#346981')

    def fechar(self):
        ps, ls = self.g['paradas'], self.g['pernas']
        ids = {p['id'] for p in ps}
        if len(ids) != len(ps):
            raise ValueError('Parada duplicada')
        for l in ls:
            if l['de'] not in ids or l['para'] not in ids:
                raise ValueError('Trecho sem parada: %s' % l)
        atividades = []
        for p in ps:
            pid = p['id']
            if not p.get('ativ'):
                continue
            a = self.a(pid)
            a['nome'] = re.sub(r' *\(opcional\)', '', a['nome'], flags=re.I)
            p.update(ai=len(atividades), ativ=a['nome'])
            if any(l['para'] == pid for l in ls):
                a.update(de='', como='')
            atividades.append(a)
            if not self.f.get(pid) and not p.get('galeria'):
                raise ValueError('Falta foto de ' + pid)
        self.d['atividades'] = atividades
        self.d['compras'] = {k: v for k, v in self.d.get('compras', {}).items() if k in ids}
        otimizacao._distribuir_pernas(atividades, ps, ls)
        otimizacao._caminhos(atividades, ps, ls)
        ajustes._recalcular(self.d)
        t = self.d['total']
        t['km_pe'] = round(sum((l.get('km') if l['modo']=='pe' else l.get('kmPeEstimado'))
                               or 0 for l in ls), 1)
        t['transportePendente'] = any('custo' in l and l['custo'] is None for l in ls)
        reais = round((t['transp'] + t['ingresso']) * otimizacao.TAXA_IENE)
        t['nota'] = 'Cerca de R$ %s por adulto, entre transporte e ingressos.' % format(reais, ',').replace(',', '.')
        if any(a.get('ingresso') is None and 'sumô' in a.get('nome', '').lower() for a in atividades):
            t['nota'] += ' O preço do sumô fica à parte.'
            t['sumoPendente'] = True
        if t['transportePendente']:
            t['nota'] += ' Falta confirmar uma tarifa.'
        return self


def modulo(n):
    if n in (2, 3):
        import escolhas_osaka as m
    elif n == 1 or n >= 16:
        import escolhas_final as m
    elif n <= 9:
        import escolhas_centro as m
    else:
        import escolhas_toquio as m
    return m


def compativel(a, b):
    return (not (a.get('grupo') and a.get('grupo') == b.get('grupo'))
            and b['id'] not in a.get('conflitos', []) and a['id'] not in b.get('conflitos', []))


def combinacoes(opcoes):
    for n in range(len(opcoes) + 1):
        for grupo in itertools.combinations(opcoes, n):
            if all(compativel(a, b) for a, b in itertools.combinations(grupo, 2)):
                yield [o['id'] for o in grupo]


class Catalogo:
    """Deduplica paradas, fotos e trechos compartilhados entre as combinações."""
    def __init__(self):
        self.banco = []
        self.indices = {}
        self.planos = {}

    def guardar(self, o):
        k = json.dumps(o, ensure_ascii=False, sort_keys=True)
        if k not in self.indices:
            self.indices[k] = len(self.banco)
            self.banco.append(o)
        return self.indices[k]

    def lista(self, itens):
        return [self.guardar(x) for x in itens]

    def dados(self, opcoes):
        return dict(opcoes=opcoes, banco=self.banco, planos=self.planos)


def preparar(n, origem, universal):
    m = modulo(n)
    op = m.opcoes(n, universal)
    if len(set(x['id'] for x in op)) != len(op):
        raise ValueError('Escolha repetida no dia %d' % n)
    for o in op:
        if not re.fullmatch('[a-z0-9-]+', o['id']):
            raise ValueError(o['id'])
        if isinstance(o.get('alt'), int):
            o['alt'] = [o['alt']]
        for i in o.get('alt') or []:
            assert i < len(origem['geo']['alternativas']), (n, o)
    dia, mapa = Catalogo(), Catalogo()
    resumos = {}
    for ids in combinacoes(op):
        chave = '.'.join(ids)
        r = Rota(origem)
        try:
            m.aplicar(n, set(ids), r, universal)
            r.fechar()
            g, d = r.g, r.d
            # Os pontos já incorporados entram numerados na rota e saem dos pinos de sugestão.
            usadas = {i for x in op if x['id'] in ids for i in x.get('alt') or []}
            for i, x in enumerate(g['alternativas']):
                if i in usadas:
                    ponto = x.pop('ponto', None)
                    if ponto:
                        alvo = next((p for p in g['paradas'] if p['lat'] == ponto['lat']
                                     and p['lng'] == ponto['lng']), None)
                        if alvo:
                            x.update(refs=[alvo['id']], parada=alvo['id'])
                x['refs'] = [pid for pid in x.get('refs', []) if r.tem(pid)]
            fs = {d['data'] + '-' + k: f for k, f in r.f.items()}
            v = viagem.dia(n, d, g, {'cidade': d['cidade']}, fs)
        except Exception as erro:
            raise ValueError('Dia %d, opções %s: %s' % (n, chave, erro)) from erro

        novas = {k: dia.guardar(f) for k, f in r.f.items() if f != origem['fotos'].get(k)}
        dia.planos[chave] = dict(p=dia.lista(g['paradas']), l=dia.lista(g['pernas']),
            a=dia.lista(d['atividades']), t=dia.guardar(d['total']), c=dia.guardar(d['compras']),
            f=novas, titulo=g['titulo'], resumo=g['resumo'], op=dia.lista(g['alternativas']),
            passe=g.get('passe'))
        mapa.planos[chave] = {k: mapa.lista(v[k]) for k in ('paradas', 'pernas', 'estacoes', 'alternativas')}
        mapa.planos[chave].update({k: v[k] for k in ('titulo', 'fatos', 'pe', 'cidades')})
        visitas = [p['ativ'].split(',')[0] for p in g['paradas']
                   if p.get('ativ') and p['tipo'] not in viagem.SEM_NUMERO]
        capa = next((r.f[p['id']]['arq'] for p in g['paradas'] if p.get('ativ')
                     and p['tipo'] not in viagem.SEM_NUMERO and r.f.get(p['id'])), None)
        fotos = [r.f[p['id']]['arq'] for p in g['paradas'] if r.f.get(p['id'])]
        resumos[chave] = dict(titulo=g['titulo'], inicio=paginas.hora(g['paradas'][0].get('cafe'))
                              or v['paradas'][0]['hora'], fim=v['paradas'][-1]['hora'],
                              pe=v.get('pe'), visitas=visitas, capa=capa, fotos=fotos)
    simples = [dict(id=x['id'], nome=x['nome']) for x in op]
    return (dia.dados(op), mapa.dados(simples), dict(opcoes=simples, planos=resumos))
