# -*- coding: utf-8 -*-
"""Agenda dos avisos do celular: das datas de venda e do embarque para o app/avisos.json.

O gerar_site.py chama escrever(). O app lê o arquivo para mostrar os próximos avisos. O serviço
na Cloudflare lê o mesmo arquivo no site publicado, de meia em meia hora, e acorda na hora de cada
aviso. Uma data corrigida no ingressos.json muda o aviso depois da publicação.

Compras: às 9h do dia em que a venda abre e 30 minutos antes. Se ela abre antes das 10h, o
primeiro aviso sai às 20h da véspera. Data aproximada tem só o das 9h.
O que já está à venda só avisa na data de 'avisarAntes', se houver.
Contagem: às 9h, de 10 em 10 dias até o embarque.
"""
import datetime as dt
import io
import json
import os

from ingressos import FORTALEZA, JAPAO, SEMANA, _dm, _hora

BASE = os.path.dirname(os.path.abspath(__file__))
ARQ = 'app/avisos.json'
SERVICO = 'https://japao-2027-avisos.alloha-ops.workers.dev'
# chave pública do serviço; o par dela fica na Cloudflare. Trocar esta linha desliga os aparelhos
CHAVE = 'BB5CHWFPGnodnoULRJOEzumQCgVx0Um_68exHXFsaONt9DfSC_oRVieONUUNXxdcs16dXa6P2uiDrdX7JAuNlz8'
CONTAGEM = (70, 60, 50, 40, 30, 20, 10)
MANHA, NOITE = 9, 20


def _as(d):
    return ('à ' if d.hour == 1 else 'às ') + _hora(d)


def _maiuscula(s):
    return s[0].upper() + s[1:]


def _fim_do_dia(d):
    return d.replace(hour=23, minute=59, second=59)


def _aviso(nome, tipo, tag, quando, ate, titulo, texto, abrir):
    """quando: hora do envio. ate: depois disso o aviso perde o sentido e não é mais entregue."""
    no_japao = ' no Japão' if quando.utcoffset() == dt.timedelta(hours=9) else ''
    return {
        # a data entra no nome: se a venda mudar de dia, o aviso novo sai mesmo que o antigo já tenha saído
        'id': '%s-%s' % (nome, quando.strftime('%m%d%H')), 'tipo': tipo, 'tag': tag,
        'quando': quando.isoformat(), 'ate': ate.isoformat(),
        'rotulo': '%s, %02d/%02d, %s%s' % (SEMANA[quando.weekday()], quando.day, quando.month, _as(quando), no_japao),
        'titulo': titulo, 'texto': texto, 'abrir': abrir,
    }


def _contagem(embarque):
    saida = []
    for n in CONTAGEM:
        q = (embarque - dt.timedelta(days=n)).replace(hour=MANHA, minute=0)
        saida.append(_aviso('contagem-%d' % n, 'contagem', 'contagem', q, _fim_do_dia(q),
                            'Faltam %d dias para o embarque' % n,
                            'Embarque em Fortaleza %s %s, %02d/%02d, %s.' % (
                                'no' if embarque.weekday() > 4 else 'na', SEMANA[embarque.weekday()],
                                embarque.day, embarque.month, _as(embarque)),
                            'index.html'))
    return saida


def _texto(i, comeco=''):
    """O que fazer na compra. O dia da visita entra quando o texto não o traz."""
    fazer = i.get('avisarTexto') or i['comprar']
    dia = _dm(i['visita'])
    para = '' if dia in fazer else 'para ' + dia
    if comeco:
        frase = ('' if i['obrigatorio'] else 'Opcional. ') + comeco + (', ' + para if para else '')
    else:
        frase = _maiuscula(', '.join(x for x in ('' if i['obrigatorio'] else 'opcional', para) if x) or ' ').strip()
    return (frase + '. ' if frase else '') + fazer


def _compra(i, chegada, volta):
    abre, pagina = i['_quando'], 'ingressos.html#' + i['id']
    # do dia seguinte à chegada até a volta, a hora que vale é a do Japão
    fuso = JAPAO if chegada < abre.astimezone(JAPAO).date() <= volta else FORTALEZA
    onde = ' no Japão' if fuso is JAPAO else ''
    d = abre.astimezone(fuso)
    manha = d.replace(hour=MANHA, minute=0)
    nome = i.get('avisar') or i['nome']
    faz, o_que = ('Reserve', 'A reserva') if i['tipo'] == 'mesa' else ('Compre', 'A venda')
    novo = lambda parte, *a: _aviso(i['id'] + parte, 'compras', 'compra-' + i['id'], *a, pagina)
    saida = []
    if i.get('avisarAntes'):
        a = i['avisarAntes']
        q = dt.datetime.fromisoformat(a['quando'])
        saida.append(novo('-antes', q, _fim_do_dia(q), a['titulo'], a['texto']))
    if i.get('aberto'):
        return saida
    if i.get('abreTexto'):
        return saida + [novo('-dia', manha, _fim_do_dia(manha), nome, _texto(i))]
    if d.hour <= MANHA:
        q = (d - dt.timedelta(days=1)).replace(hour=NOITE, minute=0)
        noite = 'na virada de %02d para %02d/%02d' % (q.day, d.day, d.month) if d.hour == 0 else 'nesta madrugada' if d.hour < 6 else 'amanhã cedo'
        saida.append(novo('-vespera', q, d + dt.timedelta(hours=12),
                          '%s %s de %02d/%02d%s: %s' % (faz, _as(d), d.day, d.month, onde, nome),
                          _texto(i, '%s abre %s' % (o_que, noite))))
    else:
        saida.append(novo('-dia', manha, _fim_do_dia(manha), '%s hoje %s%s: %s' % (faz, _as(d), onde, nome), _texto(i)))
    saida.append(novo('-30min', d - dt.timedelta(minutes=30), d, 'Faltam 30 minutos: ' + nome,
                      _texto(i, '%s abre %s%s' % (o_que, _as(d), onde))))
    return saida


def montar(cfg):
    """A hora do embarque e todos os avisos, em ordem."""
    viagem = json.loads(io.open(os.path.join(BASE, 'remarcacao.json'), encoding='utf-8').read())['viagem']
    embarque = dt.datetime.fromisoformat(viagem['embarque'])
    chegada, volta = (dt.date.fromisoformat(viagem[k]) for k in ('inicioJapao', 'fimJapao'))
    lista = _contagem(embarque)
    for i in cfg['itens']:
        if i.get('abreTexto') and not i.get('avisar') and not i.get('aberto'):
            raise SystemExit("ingressos.json: %s tem data aproximada e precisa de 'avisar', o título do aviso" % i['nome'])
        lista += _compra(i, chegada, volta)
    lista.sort(key=lambda a: (dt.datetime.fromisoformat(a['quando']), a['id']))
    return embarque, lista


def escrever(cfg, travar):
    """Grava o app/avisos.json, um aviso por linha. 'travar' é a verificação de nomes do gerador."""
    embarque, lista = montar(cfg)
    linha = lambda o: json.dumps(o, ensure_ascii=False)
    texto = '{\n"servico": %s,\n"chave": %s,\n"embarque": %s,\n"avisos": [\n%s\n]\n}\n' % (
        linha(SERVICO), linha(CHAVE), linha(embarque.isoformat()), ',\n'.join(linha(a) for a in lista))
    io.open(os.path.join(BASE, ARQ), 'w', encoding='utf-8', newline='\n').write(travar(texto, ARQ))
    print('OK  %-15s %d avisos, de %s a %s' % ('avisos.json', len(lista), _dm(lista[0]['quando']), _dm(lista[-1]['quando'])))
