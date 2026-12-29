# -*- coding: utf-8 -*-
"""Grava o roteiro final — com todos os ajustes aplicados — numa planilha nova.

    python exportar_xlsx.py [destino.xlsx]

Sem destino, sai em 'Roteiro Japao - FINAL.xlsx', na pasta acima, ao lado da planilha
original. A exportação usa o roteiro padrão do site, com todas as opções desligadas.
As compras vêm do ingressos.json. O total de cada hospedagem é lido da planilha original,
onde os pagamentos são corrigidos.

Por que um arquivo separado e não a planilha de sempre:

  * 'Roteiro Japão.xlsx' é a FONTE. O gerar_site.py reextrai sozinho quando ela fica
    mais nova que o dados.json; reescrever a fonte com o resultado dos ajustes faria
    o roteiro já ajustado voltar como entrada e os ajustes serem aplicados de novo,
    por cima de si mesmos. Os pares de 'limpeza' também deixariam de casar, porque o
    texto cru que eles procuram não existiria mais.
  * A planilha original tem a aba do acerto financeiro entre as famílias. Este arquivo
    nasce do zero, só com o roteiro, então pode ser mandado para o grupo inteiro.

Ou seja: a fonte continua sendo a planilha antiga mais o ajustes.json e o
otimizacao.json. Este arquivo é uma fotografia do resultado, para ler, imprimir e
compartilhar.
"""
import datetime
import io
import json
import os
import re
import sys
import textwrap

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

import ajustes
import escolhas
import extrair
import ingressos
import otimizacao
from trajetos import caminho, listadas, trajetos

BASE = os.path.dirname(os.path.abspath(__file__))
DESTINO = (sys.argv[1] if len(sys.argv) > 1 else
           os.path.join(os.path.dirname(BASE), 'Roteiro Japao - FINAL.xlsx'))

TINTA = {'osaka': 'FFE8D9', 'kyoto': 'E5E9F7', 'fuji': 'DEEDE4', 'tokyo': 'F3E2EE'}
ESCURO, MEIO, CLARO = '1F2933', '52606D', 'F5F7FA'
BORDA = Border(bottom=Side(style='thin', color='D8DEE6'))
DIA, INTEIRO, KM = 'dd/mm/yyyy', '#,##0;-#,##0;"–"', '#,##0.0;-#,##0.0;"–"'
CIDADES = {'Quioto': 'Kyoto', 'Tokyo': 'Tóquio'}
# o site manda o leitor a outra parte da página; na planilha a referência diz onde fica
REMISSOES = [
    ('no guia do alto da página', 'no guia do site'),
    ('veja a alternativa do dia', 'veja no site a alternativa do dia'),
    ('nas alternativas de ', 'no site, nas alternativas de '),
    ('está em Voos e hospedagens', 'está no site, em Voos e hospedagens'),
    ('estão na página de cada dia', 'estão na aba Roteiro'),
]


def fonte(**k):
    return Font(name='Calibri', **dict({'size': 10}, **k))


def texto(v):
    v = '' if v is None or v == '—' else str(v)
    for de, para in REMISSOES:
        v = v.replace(de, para)
    if re.search(r'(alto|fim|começo) da página|(na|nesta|desta) página', v):
        raise SystemExit('texto que só faz sentido no site: %s' % v)
    return v


def com_h(v):
    """'02:10' vira '2h10', a grafia do resto do roteiro."""
    return re.sub(r'\b0?(\d{1,2}):(\d\d)\b', r'\1h\2', v or '')


def data(v):
    return datetime.date.fromisoformat(v) if v else None


def hora(v):
    """Hora de verdade, ou o texto que o programa anterior usa no lugar dela, como 'Livre'."""
    # O horário do café também pode vir na grafia usada nos cartões do site.
    v = re.sub(r'^(\d{1,2})h(\d\d)?$', lambda m: f'{int(m[1]):02d}:{m[2] or "00"}', v or '')
    return datetime.time.fromisoformat(v) if re.fullmatch(r'\d\d:\d\d', v or '') else v or None


def formato_hora(v):
    """'9h' e '8h15', como no site, sem deixar de ser hora para o Excel."""
    return 'h"h"mm' if getattr(v, 'minute', 0) else 'h"h"'


def minutos(v):
    return v.hour * 60 + v.minute if isinstance(v, datetime.time) else None


def duracao(m):
    return '%d min' % m if m < 60 else '%dh%s' % (m // 60, '%02d' % (m % 60) if m % 60 else '')


def alinhar(c):
    """Texto com recuo, para não encostar no número da coluna anterior; hora e data ao centro."""
    if isinstance(c.value, (datetime.time, datetime.date)):
        c.alignment = Alignment(vertical='top', horizontal='center')
    elif isinstance(c.value, (int, float)):
        c.alignment = Alignment(vertical='top', horizontal='right')
    else:
        c.alignment = Alignment(vertical='top', horizontal='left', indent=1, wrap_text=True)


def cabecalho(ws, titulos, larguras):
    ws.append(titulos)
    for i, (t, w) in enumerate(zip(titulos, larguras), 1):
        c = ws.cell(row=1, column=i)
        c.font = fonte(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=ESCURO)
        c.alignment = Alignment(vertical='center', horizontal='left', indent=1, wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 28
    ws.freeze_panes = 'A2'


def alinhar_titulos(ws):
    """O título de cada coluna acompanha o alinhamento dos valores dela."""
    for coluna in ws.iter_cols():
        c = next((c for c in coluna[1:] if c.value is not None), None)
        if c is not None and c.alignment.horizontal in ('right', 'center'):
            coluna[0].alignment = Alignment(vertical='center', horizontal=c.alignment.horizontal)


def altura(ws, linha, larguras):
    """Altura pelo texto: no celular a planilha abre sem recalcular as linhas."""
    n = 1
    for i, w in enumerate(larguras, 1):
        v = ws.cell(row=linha, column=i).value
        if isinstance(v, str):
            n = max(n, sum(len(textwrap.wrap(t, max(4, int((w - 1) * 1.05)))) or 1 for t in v.split('\n')))
    ws.row_dimensions[linha].height = max(18, n * 13.2 + 5)


# ---------------------------------------------------------------- aba Roteiro

def roteiro_padrao(djs, geo, fotos):
    """Aplica as mesmas escolhas iniciais do site antes de somar os dias."""
    cfg = otimizacao.carregar()
    # Validar as referências enquanto as paradas opcionais ainda existem.
    compras = ingressos.carregar(geo)
    for n, dia in enumerate(djs['dias'], 1):
        data_dia = dia['data']
        if otimizacao._novo(cfg, data_dia) is False:
            continue
        g = geo[data_dia]
        for p in g['paradas']:
            if p.get('ativ'):
                a = otimizacao._atividade(dia, p['ativ'])
                p['ai'] = dia['atividades'].index(a)
        cartoes = {k.split('-', 3)[3]: v for k, v in fotos.items() if k.startswith(data_dia + '-')}
        dados = dict(dia, compras=ingressos.por_parada(compras, data_dia))
        rota = escolhas.Rota(dict(dia=dados, geo=g, fotos=cartoes))
        escolhas.modulo(n).aplicar(n, set(), rota, False)
        rota.fechar()
        djs['dias'][n - 1], geo[data_dia] = rota.d, rota.g

    ajustes._refazer_resumo(djs, False)
    for item in djs['resumo']:
        if item['label'].startswith('Caminhada total estimada'):
            media = item['valor'] / len(djs['dias'])
            item['nota'] = ('Em média, são %s km por dia entre as paradas. A conta exclui as caminhadas '
                            'dentro de parques, templos e lojas.' % ('%.1f' % media).replace('.', ','))
    for lista in ('itens', 'noDia'):
        compras[lista] = [i for i in compras[lista] if not i.get('parada') or
                          any(p['id'] == i['parada'] for p in geo[i['visita']]['paradas'])]
    return compras

def lugar(p):
    """Nome curto de uma parada, para a coluna De: 'Almoço no Tennoji MIO' vira 'Tennoji MIO'."""
    if p.get('destino'):
        nome = re.sub(r'^(o|a|os|as) ', '', p['destino'])
    else:
        nome = re.split(r' \(|, ', p.get('nome') or p.get('ativ') or '')[0]
        nome = re.sub(r'^(Almoço|Jantar|Check-in|Check-out|Chegada|Malas|Hanami|Sakura)( .*?)? (em|no|na|ao) ', '', nome)
    return nome if nome.startswith('teamLab') else nome[0].upper() + nome[1:]


def periodo(nome, a, h):
    if nome.startswith('Almoço'):
        return 'Almoço'
    if a.get('periodo') in ('Manhã', 'Tarde', 'Noite'):
        return a['periodo']
    h = minutos(h) or 0
    return 'Noite' if h >= 18 * 60 or nome.startswith('Jantar') else 'Tarde' if h >= 12 * 60 else 'Manhã'


def observacoes(a, p):
    partes = [texto(a.get('obs')) or texto(p.get('texto'))]
    for rotulo, campo in (('O que ver', 'must'), ('Comer', 'comidas'), ('Comprar', 'compras')):
        if p.get(campo):
            partes.append('%s: %s.' % (rotulo, ' · '.join(x.rstrip('.') for x in p[campo])))
    if p.get('alerta'):
        partes.append('Atenção: ' + texto(p['alerta']))
    return '\n'.join(x for x in partes if x)


def linhas_do_dia(dia, g):
    """Uma linha por parada, na ordem do percurso: saída, visitas, refeições e chegada."""
    atividades = {a['nome']: a for a in dia['atividades']}
    por_id = {p['id']: p for p in g['paradas']}
    lista = listadas(g)
    donos = trajetos(g, [p['id'] for p in lista])
    # com um pacote desligado, o dia volta às tarifas da planilha original, por atividade
    mapa = abs(sum(t.get('custo') or 0 for t in g['pernas']) - dia['total']['transp']) < .06
    linhas = []
    for p in lista:
        if p.get('cafe'):
            inicio, fim = hora(p['cafe']), hora(p['fimCafe'])
            linhas.append(dict(
                hotel=False, periodo='Manhã', inicio=inicio, fim=fim, nome='Café da manhã',
                area=p['nome'], de='', como='', km=0, min=0, pe=0, transp=0, ingresso=0,
                horario='', duracao=duracao(minutos(fim) - minutos(inicio)),
                bebe='', terreno='', obs=texto(p.get('cafeTexto'))))
        a, trechos = atividades.get(p.get('ativ'), {}), donos[p['id']]
        hotel = p['id'] in ('base', 'fim') and not a
        nome = a.get('nome') or p['nome']
        if hotel:
            nome = ('Saída do ' if p['id'] == 'base' else 'Chegada ao ') + nome
        inicio, fim = hora(p.get('hora')), hora(p.get('fim'))
        origem = por_id[trechos[0]['de']] if trechos else {}
        soma = lambda modo, campo: sum(t.get(campo) or 0 for t in trechos
                                       if modo is None or (t['modo'] == 'pe') == modo)
        linhas.append({
            'hotel': hotel, 'periodo': periodo(nome, a, inicio), 'inicio': inicio, 'fim': fim,
            'nome': nome, 'area': CIDADES.get(a.get('area'), texto(a.get('area'))),
            'de': texto(a.get('de')) if not origem or origem is p else lugar(origem),
            'como': caminho(trechos, por_id, donos),
            'km': round(soma(None, 'km'), 2), 'min': soma(False, 'min'), 'pe': soma(True, 'min'),
            'transp': soma(None, 'custo') if mapa else a.get('transp') or 0, 'ingresso': a.get('ingresso') or 0,
            'horario': texto(a.get('horario')),
            # sem hora de saída, só o trem e o voo que partem dali têm duração própria
            'duracao': duracao(minutos(fim) - minutos(inicio)) if minutos(fim) and minutos(inicio)
                       else texto(a.get('duracao')) if p.get('sai') or p['id'] == 'fim' else '',
            'bebe': texto(a.get('bebe')), 'terreno': texto(a.get('terreno')), 'obs': observacoes(a, p)})
    # o programa anterior tem atividade sem lugar no mapa, como a manhã livre de 01/04
    no_mapa = {p.get('ativ') for p in lista}
    for k, a in enumerate(dia['atividades']):
        if a['nome'] not in no_mapa:
            antes = [x['nome'] for x in linhas]
            onde = antes.index(dia['atividades'][k - 1]['nome']) + 1 if k else 0
            linhas.insert(onde, dict(
                {c: texto(a.get(c)) for c in ('nome', 'area', 'de', 'como', 'horario', 'duracao', 'bebe',
                                              'terreno', 'obs', 'periodo')},
                hotel=False, inicio=None, fim=None,
                **{c: a.get(c) or 0 for c in ('km', 'min', 'pe', 'transp', 'ingresso')}))
    for campo in ('km', 'min', 'pe', 'transp', 'ingresso'):
        if abs(sum(x[campo] for x in linhas) - dia['total'][campo]) > .06:
            raise SystemExit('%s: a soma de %s não fecha com o total do site' % (dia['data'], campo))
    return linhas


def aba_roteiro(wb, djs, geo):
    ws = wb.create_sheet('Roteiro')
    cols = ['Data', 'Semana', 'Base', 'Período', 'Início', 'Fim', 'Atividade', 'Área', 'De', 'Como',
            'Km', 'Min', 'A pé', 'Transp ¥', 'Ingresso ¥', 'Funcionamento', 'Duração',
            'Bebê', 'Terreno', 'Observações']
    larguras = [12, 10, 17, 10, 8, 8, 40, 16, 21, 41, 8, 7, 7, 10, 12, 25, 11, 15, 47, 100]
    cabecalho(ws, cols, larguras)
    n = 0
    for dia in djs['dias']:
        tinta = PatternFill('solid', fgColor=TINTA.get(dia['cidade'], CLARO))
        for k, x in enumerate(linhas_do_dia(dia, geo[dia['data']])):
            n += 1
            ws.append([data(dia['data']) if k == 0 else None, dia['semana'] if k == 0 else None,
                       dia['base'] if k == 0 else None, x['periodo'], x['inicio'], x['fim'], x['nome'],
                       x['area'], x['de'], x['como'], x['km'], x['min'], x['pe'], x['transp'],
                       x['ingresso'], x['horario'], x['duracao'], x['bebe'], x['terreno'], x['obs']])
            linha = ws.max_row
            for i in range(1, len(cols) + 1):
                c = ws.cell(row=linha, column=i)
                alinhar(c)
                c.border = BORDA
                c.font = fonte(bold=i <= 3 or (i == 7 and not x['hotel']),
                               color=MEIO if x['hotel'] and i > 3 else ESCURO)
                if i <= 3:
                    c.fill = tinta
            ws.cell(row=linha, column=1).number_format = DIA
            ws.cell(row=linha, column=5).number_format = formato_hora(x['inicio'])
            ws.cell(row=linha, column=6).number_format = formato_hora(x['fim'])
            altura(ws, linha, larguras)

        t = dia['total']
        ws.append([None] * 6 + ['TOTAL DO DIA', None, None, None, t['km'], t['min'], t['pe'], t['transp'],
                                t['ingresso'], None, None, None, None,
                                '%s km a pé. %s' % (('%.1f' % t['km_pe']).replace('.', ','), texto(t.get('nota')))])
        for i in range(1, len(cols) + 1):
            c = ws.cell(row=ws.max_row, column=i)
            c.fill = PatternFill('solid', fgColor=ESCURO)
            c.font = fonte(bold=True, color='FFFFFF')
            c.alignment = Alignment(vertical='center', indent=0 if 11 <= i <= 15 else 1,
                                    horizontal='right' if 11 <= i <= 15 else 'left')
        ws.row_dimensions[ws.max_row].height = 18

    for linha in ws.iter_rows(min_row=2, min_col=11, max_col=15):
        for c in linha:
            c.number_format = KM if c.column == 11 else INTEIRO
    alinhar_titulos(ws)
    return n


# ---------------------------------------------------------------- as outras abas

def aba_simples(wb, nome, titulos, larguras, linhas, formatos=None):
    ws = wb.create_sheet(nome)
    cabecalho(ws, titulos, larguras)
    for r in linhas:
        ws.append(r)
        for i in range(1, len(titulos) + 1):
            c = ws.cell(row=ws.max_row, column=i)
            if isinstance(c.value, str) and nome != 'Mudanças':
                c.value = texto(c.value)
            c.font = fonte()
            alinhar(c)
            c.border = BORDA
            if isinstance(c.value, datetime.time):
                c.number_format = formato_hora(c.value)
            elif isinstance(c.value, datetime.date):
                c.number_format = DIA
            elif (formatos or {}).get(i):
                c.number_format = formatos[i]
        altura(ws, ws.max_row, larguras)
    alinhar_titulos(ws)
    return ws


def abas_compras(wb, cfg):
    """O que tem data para comprar ou reservar e o que se paga na bilheteria, por adulto."""
    antes = []
    for i in cfg['itens']:
        q = ingressos.quando(i)
        quando = q['longo'][0].upper() + q['longo'][1:] + '.'
        if i.get('confianca') and not i.get('aberto'):
            quando += ' ' + ingressos.CONFIANCA[i['confianca']] + '.'
        notas = [i.get('limiteTexto'), i.get('aviso')] + i.get('regras', [])
        antes.append(['Mesa' if i['tipo'] == 'mesa' else 'Transporte' if i['tipo'] == 'transporte' else 'Ingresso',
                      'sim' if i['obrigatorio'] else 'não', i['nome'], quando, data(i['visita']),
                      hora(i['hora']) if i['tipo'] != 'data' else None, ingressos._preco(i),
                      '\n'.join('%s: %s' % (a, b) for a, b in i.get('precos', [])),
                      i['comprar'], i['semVaga'], ' '.join(x for x in notas if x), i.get('linkTexto', '')])
    # o que é obrigatório vem primeiro, na ordem em que a venda abre
    links = {i['nome']: i.get('link') for i in cfg['itens']}
    antes.sort(key=lambda r: r[1] != 'sim')
    ws = aba_simples(wb, 'Comprar antes',
                     ['Tipo', 'Obrigatório', 'O quê', 'Quando comprar', 'Dia da visita', 'Hora',
                      'Por adulto', 'Todos os preços', 'Como comprar', 'Se não houver vaga',
                      'Regras e avisos', 'Site'],
                     [11, 11, 30, 34, 11, 7, 14, 38, 60, 50, 60, 24], antes)
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=3).font = fonte(bold=True)
        if links[ws.cell(row=r, column=3).value]:
            c = ws.cell(row=r, column=12)
            c.hyperlink = links[ws.cell(row=r, column=3).value]
            c.font = fonte(color='0563C1', underline='single')
    ws = aba_simples(wb, 'Comprar no dia',
                     ['Dia', 'Lugar', 'Por adulto', 'Adolescentes e crianças', 'Entrada até', 'Nota'],
                     [11, 34, 12, 30, 12, 90],
                     [[data(i['visita']), i['nome'], i['adulto'], i['jovens'], i['limite'], i['nota']]
                      for i in cfg['noDia']])
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=2).font = fonte(bold=True)
    return len(antes)


def aba_mudancas(wb):
    """O histórico das decisões, com o motivo de cada uma, que o site não mostra."""
    cfg = otimizacao.carregar()
    linhas = [[m.get('quando', 'dezembro de 2026'), m.get('tipo', 'mover'), m['dia'], m['nome'], m['motivo']]
              for m in cfg['mudancas'] if cfg['pacotes'].get(m.get('pacote'), True)]
    ops = json.loads(io.open(os.path.join(BASE, 'ajustes.json'), encoding='utf-8').read())
    for op in ops['operacoes']:
        tipo = op['tipo']
        if tipo == 'mover':
            dia = '%s → %s' % (op.get('de', '?'), op.get('para') or 'CORTADO')
        elif tipo == 'reatribuir':
            dia = ' / '.join('%s → %s' % kv for kv in op['troca'].items())
        else:
            dia = op.get('dia', '')
        dia = re.sub(r'2027-(\d\d)-(\d\d)', r'\2/\1', dia)
        alvo = op.get('nome') or (op.get('atividade') or {}).get('nome') or ''
        if alvo.startswith('Kappabashi'):
            alvo = cfg['nomes'].get(alvo, alvo)
        if tipo == 'nota':
            alvo = (op.get('texto', '')[:120] + '…') if op.get('texto') else ''
        linhas.append(['até setembro de 2026', tipo, dia, alvo, op.get('motivo', '')])
    aba_simples(wb, 'Mudanças', ['#', 'Decidido em', 'Tipo', 'Dia', 'O quê', 'Por quê'],
                [5, 23, 14, 20, 46, 110], [[n] + r for n, r in enumerate(linhas, 1)])
    return len(linhas)


def main():
    def ler(*caminho):
        return json.loads(io.open(os.path.join(BASE, *caminho), encoding='utf-8').read())
    fotos = ler('fotos', 'paradas.json')
    djs, geo = otimizacao.montar(ler('dados.json'), ler('mapa', 'pontos.json'), fotos)
    compras = roteiro_padrao(djs, geo, fotos)

    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    capa = wb.create_sheet('Leia-me')
    capa.column_dimensions['A'].width = 130
    capa.sheet_view.showGridLines = False
    hoje = datetime.date.today().strftime('%d/%m/%Y')
    for linha, estilo in [
        ('Japão 2027, roteiro final', 'titulo'),
        ('15 de março a 1 de abril de 2027 · 18 dias, 17 noites · 13 pessoas', 'sub'),
        ('Osaka de 15 a 18/03, Kyoto de 18 a 22/03, Fuji de 22 a 23/03, Tóquio de 23 a 30/03 e Osaka de 30/03 a 01/04.', 'sub'),
        ('', ''),
        ('Gerado em %s com o roteiro padrão do site. As escolhas feitas no celular ficam no aparelho.' % hoje, ''),
        ('Preços em ienes, por adulto. ¥1 = R$ 0,033.', ''),
        ('', ''),
        ('Roteiro: cada linha é uma parada, com a hora de chegada e a de saída. De, Como, Km, Min, A pé e Transp ¥ descrevem o trajeto até ela.', ''),
        ('Comprar antes: ingressos, trens, ônibus e mesas, na ordem em que a venda abre, com a hora de Fortaleza.', ''),
        ('Comprar no dia: o que se paga na bilheteria e até que horas dá para entrar.', ''),
        ('Mudanças: o que foi trocado em relação à planilha original, e por quê. As mais recentes vêm primeiro.', ''),
        ('Resumo: distância, tempo em transporte e custo da viagem toda.', ''),
        ('Alertas: feriados, carrinhos, sakura, conexões dos voos e documentos.', ''),
        ('Voos e Hospedagem: como estão nas reservas.', ''),
        ('', ''),
        ('Esta planilha é uma cópia do roteiro. Mudar um valor aqui não altera o site.', 'nota'),
    ]:
        capa.append([linha])
        c = capa.cell(row=capa.max_row, column=1)
        c.alignment = Alignment(wrap_text=True, vertical='center')
        c.font = {'titulo': fonte(bold=True, size=20, color=ESCURO), 'sub': fonte(size=12, color=MEIO),
                  'nota': fonte(italic=True, color=MEIO)}.get(estilo, fonte(size=11))
        capa.row_dimensions[capa.max_row].height = 30 if estilo == 'titulo' else 18

    n_linhas = aba_roteiro(wb, djs, geo)
    n_compras = abas_compras(wb, compras)
    n_ops = aba_mudancas(wb)

    ws = aba_simples(wb, 'Resumo', ['Item', 'Valor', 'Unidade', 'Nota'], [44, 12, 10, 90],
                     [[r.get('label'), r.get('valor'), r.get('unidade') or 'R$', r.get('nota')]
                      for r in djs.get('resumo', [])])
    for r in range(2, ws.max_row + 1):
        ws.cell(row=r, column=2).number_format = KM if ws.cell(row=r, column=3).value == 'km' else INTEIRO

    avisos = [[n.get('titulo'), n.get('texto')] for n in djs.get('notas', []) + djs.get('voosNotas', [])]
    aba_simples(wb, 'Alertas', ['#', 'Assunto', 'Detalhe'], [5, 42, 130],
                [[n] + r for n, r in enumerate(avisos, 1)])

    aba_simples(wb, 'Voos', ['Voo', 'Origem', 'Destino', 'Saída', 'Hora', 'Chegada',
                             'Hora', 'Duração', 'Conexão', 'Observações'],
                [10, 24, 24, 12, 8, 12, 8, 10, 26, 70],
                [[v.get('numero'), v.get('origem'), v.get('destino'), data(v.get('saidaData')),
                  hora(v.get('saidaHora')), data(v.get('chegadaData')), hora(v.get('chegadaHora')),
                  v.get('duracao'), com_h(v.get('conexao')), com_h(v.get('obs'))]
                 for v in djs.get('voos', [])])

    hosp = djs.get('hospedagem', {})
    pago = {(h['checkin'], h['checkout']): h['total'] for h in extrair.extrair()['hospedagem']['a']}
    aba_simples(wb, 'Hospedagem', ['Reserva', 'Hotel', 'Cidade', 'Check-in', 'Check-out',
                                   'Noites', 'Total R$', 'Situação'], [12, 46, 16, 12, 12, 9, 13, 80],
                [['confirmada' if g == 'a' else 'cancelada', h.get('hotel'), CIDADES.get(h.get('cidade'), h.get('cidade')), data(h.get('checkin')),
                  data(h.get('checkout')), h.get('noites'),
                  (g == 'a' and pago.get((h.get('checkin'), h.get('checkout')))) or h.get('total'),
                  h.get('status')]
                 for g in ('a', 'b') for h in hosp.get(g, [])], {7: '#,##0.00'})

    wb.save(DESTINO)
    print('OK  %d dias, %d linhas de roteiro, %d compras, %d avisos, %d decisões'
          % (len(djs['dias']), n_linhas, n_compras, len(avisos), n_ops))
    print('->', DESTINO, os.path.getsize(DESTINO), 'bytes')


if __name__ == '__main__':
    main()
