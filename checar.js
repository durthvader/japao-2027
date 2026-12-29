/* Confere as paginas geradas antes de publicar.
 *
 *     node checar.js
 *
 * Olha o que o gerar_site.py nao tem como ver: se o JavaScript embutido realmente
 * roda, se alguma perna do mapa aponta para uma parada que nao existe, se duas
 * paradas do mesmo dia acabaram com a mesma foto, se algum card ficou sem foto ou
 * com foto de noite em visita de dia, se algum card de alternativa ficou sem
 * destino, se um link leva a uma parada ou compra que mudou de lugar,
 * se o mapa da viagem numera as paradas como as paginas dos dias,
 * se a lista do que o app guarda no celular bate com os arquivos do disco,
 * se cada compra que ainda vai abrir tem aviso e cada aviso leva a um ponto que existe,
 * e se sobrou bastidor ou nome pessoal dentro do HTML.
 *
 * Sai com codigo 1 se achar qualquer coisa — da para pendurar num hook.
 */
const crypto = require('crypto');
const fs = require('fs');
const vm = require('vm');
const path = require('path');

const BASE = __dirname;
let problemas = 0;

function aviso(arq, msg) {
  console.log('  ! ' + arq + ': ' + msg);
  problemas++;
}

/* A constante termina em "};" que pode ter um comentario na mesma linha. */
function constante(html, nome) {
  const re = new RegExp('const ' + nome + '\\s*=\\s*(\\{[\\s\\S]*?\\});[ \\t]*(?:\\/\\/[^\\n]*)?\\n');
  const m = html.match(re);
  if (!m) return null;
  try {
    return JSON.parse(m[1]);
  } catch (e) {
    return { __erro: e.message };
  }
}

const PAGINAS_SITE = [
  'index.html',
  'roteiro.html',
  'ingressos.html',
  'logistica.html',
  'mapa.html',
  'seul.html',
  'guias.html',
  'preparacao.html',
  'app.html',
];
const OBSOLETAS = [
  'remarcacao.html',
  'numeros.html',
  'atlas.html',
  'timelapse.html',
  'comer.html',
  'compras.html',
  'planob.html',
];
const AREAS_SIDEBAR = [...PAGINAS_SITE, 'financeiro/index.html'];
const AREAS_BOTTOM_NAV = ['index.html', 'roteiro.html', 'ingressos.html', 'mapa.html'];
const AREAS_MORE_DRAWER = ['logistica.html', 'preparacao.html', 'guias.html', 'seul.html', 'app.html', 'financeiro/index.html'];
const ESQUEMAS_EXTERNOS = /^(https?:|mailto:|tel:|data:|javascript:)/i;
const SAZONAL_PROIBIDO = [
  { rotulo: 'Starbright Christmas', re: /starbright\s+christmas/i },
  { rotulo: 'dezembro de 2026', re: /dezembro\s+de\s+2026/i },
  { rotulo: 'VADE', re: /\bVADE\b/i },
];

for (const p of PAGINAS_SITE) {
  if (!fs.existsSync(path.join(BASE, p))) {
    aviso(p, 'pagina consolidada obrigatoria ausente em site/');
  }
}
for (let d = 1; d <= 18; d++) {
  const nomeDia = 'dia-' + String(d).padStart(2, '0') + '.html';
  if (!fs.existsSync(path.join(BASE, nomeDia))) {
    aviso(nomeDia, 'pagina diaria obrigatoria ausente em site/');
  }
}
for (const obs of OBSOLETAS) {
  if (fs.existsSync(path.join(BASE, obs))) {
    aviso(obs, 'arquivo HTML obsoleto ainda existe em site/ (deve ser removido)');
  }
}
const paginas = fs.readdirSync(BASE)
  .filter(f => /^dia-\d\d\.html$/.test(f) || PAGINAS_SITE.includes(f))
  .sort();

function limparHtmlParaInspecao(html) {
  return html
    .replace(/<!--[\s\S]*?-->/g, '')
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '')
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, '');
}

function removerComentariosJs(js) {
  return js.replace(
    /\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\\r\n])*"|'(?:\\.|[^'\\\r\n])*'|`(?:\\.|[^`\\])*`|(^|[\t ;{}(),=])\/\/[^\r\n]*/gm,
    (m, p1) => {
      if (m.startsWith('/*')) return ' ';
      if (p1 !== undefined) return p1 + ' ';
      return m;
    }
  );
}

function removerFuncoesNomeadas(js) {
  const re = /\bfunction\s+[A-Za-z_$][\w$]*\s*\([^)]*\)\s*\{/g;
  let saida = '';
  let ultimo = 0;
  let m;
  while ((m = re.exec(js)) !== null) {
    saida += js.slice(ultimo, m.index) + ' ';
    let i = m.index + m[0].length - 1;
    let n = 0;
    do {
      if (js[i] === '{') n++;
      else if (js[i] === '}') n--;
      i++;
    } while (n > 0 && i < js.length);
    ultimo = i;
    re.lastIndex = i;
  }
  return saida + js.slice(ultimo);
}

function extrairBlocoTag(htmlLimpo, reAbertura) {
  const m = htmlLimpo.match(reAbertura);
  if (!m) return null;
  const tag = m[1].toLowerCase();
  const reTag = new RegExp('<(\\/?)' + tag + '(?=\\s|>|\\/)[^>]*>', 'gi');
  reTag.lastIndex = m.index;
  let profundidade = 0;
  let match;
  while ((match = reTag.exec(htmlLimpo)) !== null) {
    const ehFechamento = match[1] === '/';
    const ehAutoFechamento = !ehFechamento && /\/\s*>$/.test(match[0]);
    if (ehFechamento) {
      profundidade--;
      if (profundidade === 0) return htmlLimpo.slice(m.index, reTag.lastIndex);
    } else if (!ehAutoFechamento) {
      profundidade++;
    }
  }
  return null;
}

function extrairLinks(htmlBloco) {
  const links = [];
  for (const m of htmlBloco.matchAll(/<a(?=\s|>)([^>]*)>/gi)) {
    const attrs = m[1];
    const mh = attrs.match(/(?:^|\s)href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/i);
    if (!mh) continue;
    const href = (mh[1] ?? mh[2] ?? mh[3] ?? '').trim();
    const ma = attrs.match(/(?:^|\s)aria-current\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/i);
    const ariaCurrent = ma ? (ma[1] ?? ma[2] ?? ma[3] ?? '').trim() : '';
    links.push({ href, ariaCurrent });
  }
  return links;
}

function limparHref(href) {
  return href.split('#')[0].split('?')[0];
}

function verificarLinks(arqRel, htmlLimpo, baseDir) {
  const extraidos = extrairLinks(htmlLimpo);
  const resolvidos = [];
  for (const l of extraidos) {
    if (!l.href) {
      aviso(arqRel, 'link <a> com href vazio');
      continue;
    }
    if (l.href.startsWith('#') || ESQUEMAS_EXTERNOS.test(l.href)) continue;
    const limpo = limparHref(l.href);
    if (!limpo) continue;
    if (arqRel === 'financeiro/index.html' && limpo.startsWith('/api/')) continue;

    const norm = limpo.replace(/\\/g, '/');
    const nomeBase = path.posix.basename(norm);
    if (OBSOLETAS.includes(nomeBase)) {
      aviso(arqRel, 'link interno aponta para pagina obsoleta: ' + l.href);
      continue;
    }
    if (norm.startsWith('/')) {
      aviso(arqRel, 'link interno absoluto pela raiz quebra em file://: ' + l.href);
      continue;
    }
    const destino = path.resolve(baseDir, limpo);
    if (destino !== BASE && !destino.startsWith(BASE + path.sep)) {
      aviso(arqRel, 'link interno escapa da pasta site/: ' + l.href);
      continue;
    }
    if (!fs.existsSync(destino)) {
      aviso(arqRel, 'link interno quebrado (arquivo nao encontrado): ' + l.href);
      continue;
    }
    resolvidos.push({ href: l.href, limpo: norm, destino, ariaCurrent: l.ariaCurrent });
  }
  return resolvidos;
}

/* Um link com # para outra pagina nao quebra quando a parada muda de dia: ele abre a pagina
 * no topo e ninguem percebe. As ancoras fixas estao no HTML; os cartoes das paradas (c-p3)
 * o navegador monta, entao a conferencia deles e pela lista de paradas do dia. */
const cacheAncoras = Object.create(null);
function ancorasDe(arq) {
  if (cacheAncoras[arq]) return cacheAncoras[arq];
  const html = fs.readFileSync(path.join(BASE, arq), 'utf8');
  const ids = new Set([...limparHtmlParaInspecao(html).matchAll(/\sid="([^"]+)"/g)].map(m => m[1]));
  if (/^dia-/.test(arq)) {
    const geo = constante(html, 'GEO');
    for (const p of (geo && geo.paradas) || []) ids.add('c-' + p.id);
    (geo?.alternativas || []).forEach((_, i) => ids.add('alt-' + i));
  }
  if (arq === 'mapa.html') {          // enderecos que o script entende: #toquio, #toquio-26 e #dia-12
    const mapa = constante(html, 'DADOS');
    for (const d of (mapa && mapa.dias) || []) ids.add('dia-' + d.n);
    for (const c of (mapa && mapa.cidades) || []) {
      ids.add(c.slug);
      for (const d of mapa.dias) if (d.cidades.includes(c.id)) ids.add(c.slug + '-' + Number(d.data.slice(8)));
    }
  }
  return (cacheAncoras[arq] = ids);
}

function verificarAncoras(arq, html) {
  const vistos = new Set();
  // vale tambem para os enderecos que chegam dentro dos dados, como os pinos do mapa
  for (const m of html.matchAll(/["']([a-z0-9-]+\.html)?#([A-Za-z][\w-]*)["']/g)) {
    if (vistos.has(m[0]) || /^i-/.test(m[2])) continue;
    vistos.add(m[0]);
    const destino = m[1] || arq;
    if (!m[1] && !html.includes('href="#' + m[2] + '"')) continue;
    if (!fs.existsSync(path.join(BASE, destino))) continue;      // ja apontado em verificarLinks
    if (!ancorasDe(destino).has(m[2])) aviso(arq, 'link para um ponto que nao existe: ' + destino + '#' + m[2]);
  }
  for (const m of new Set([...html.matchAll(/href="#(i-[\w-]+)"/g)].map(x => x[1]))) {
    if (!html.includes('<symbol id="' + m + '"')) aviso(arq, 'icone inexistente no sprite: ' + m);
  }
}

/* O mapa da viagem repete os 18 dias. O numero de cada parada, a foto e o endereco do card
 * precisam ser os mesmos da pagina do dia, porque o balao leva de um para o outro. */
const SEM_NUMERO = new Set(['base', 'hospedagem', 'evento', 'estacao']);

function conferirNumeros(onde, pontos) {
  let n = 0;
  for (const p of pontos) {
    const esperado = SEM_NUMERO.has(p.tipo) ? undefined : ++n;
    if (p.n !== esperado) aviso(onde, 'numeração incorreta em ' + p.id + ', esperado ' + (esperado || 'ícone'));
  }
  return n;
}

function verificarMapaDaViagem(parque = false) {
  const mapa = constante(fs.readFileSync(path.join(BASE, 'mapa.html'), 'utf8'), parque ? 'UNIVERSAL' : 'DADOS');
  if (!mapa || mapa.__erro) { aviso('mapa.html', 'dados do mapa ausentes ou invalidos'); return; }
  let paradas = 0;
  if (mapa.dias.length !== (parque ? 2 : 18)) aviso('mapa.html', 'o mapa tem ' + mapa.dias.length + ' dias');
  for (const d of mapa.dias) {
    const pagina = fs.readFileSync(path.join(BASE, d.url), 'utf8');
    const plano = parque ? constante(pagina, 'UNIVERSAL') : null;
    const geo = plano ? plano.geo : constante(pagina, 'GEO');
    const fotos = plano ? plano.fotos : constante(pagina, 'FOTOS');
    const doDia = Object.fromEntries(geo.paradas.map(p => [p.id, p]));
    const n = geo.paradas.filter(p => p.n).length;
    const onde = (id) => 'dia ' + d.n + ', parada ' + id;
    if (!d.cidades.length) aviso('mapa.html', 'dia ' + d.n + ' sem cidade');
    if (d.paradas.filter(p => p.n).length !== n) aviso('mapa.html', 'dia ' + d.n + ' com outra quantidade de paradas numeradas');
    for (const p of d.paradas) {
      paradas++;
      if (!doDia[p.id]) aviso('mapa.html', onde(p.id) + ' nao existe na pagina do dia');
      else if (p.n !== doDia[p.id].n) aviso('mapa.html', onde(p.id) + ' tem outro numero na pagina do dia');
      if (!p.foto && !p.galeria && !p.ponta) aviso('mapa.html', onde(p.id) + ' sem foto');
      if (p.foto?.arq !== fotos[p.id]?.arq || p.galeria !== doDia[p.id]?.galeria) {
        aviso('mapa.html', onde(p.id) + ' com foto ou galeria diferente da página do dia');
      }
      if (!p.hora) aviso('mapa.html', onde(p.id) + ' sem hora');
    }
    const lugares = new Set(d.paradas.map(p => p.id).concat(d.estacoes.map(s => s[0])));
    for (const t of d.pernas) if (!lugares.has(t[0]) || !lugares.has(t[1])) aviso('mapa.html', 'dia ' + d.n + ' com trecho solto: ' + t[0] + ' a ' + t[1]);
    for (const [i, x] of (geo.alternativas || []).entries()) {
      if (x.ponto && !d.alternativas.some(a => (a.i || 0) === i)) {
        aviso('mapa.html', 'dia ' + d.n + ' sem o ponto ' + x.ponto.nome);
      }
    }
    for (const a of d.alternativas) {
      const x = (geo.alternativas || [])[a.i || 0];
      if (!x || x.titulo !== a.titulo) aviso('mapa.html', 'dia ' + d.n + ' com alternativa trocada: ' + a.titulo);
      if (a.galeria && a.galeria === x?.galeria && !a.foto) continue;
      if (!a.foto || a.foto.arq !== fotos['alt' + (a.i || 0)]?.arq) {
        aviso('mapa.html', 'dia ' + d.n + ' sem a foto própria de ' + a.nome);
      }
    }
  }
  console.log('mapa da viagem   ' + mapa.dias.length + ' dias e ' + paradas + ' paradas iguais aos das paginas dos dias');
}

/* Um lembrete por venda que ainda vai abrir; quem ja esta a venda fica fora do calendario. */
function verificarAgenda(parque = false) {
  const arquivo = parque ? 'ingressos-universal.ics' : 'ingressos.ics';
  const f = path.join(BASE, arquivo);
  if (!fs.existsSync(f)) {
    aviso(arquivo, 'calendario de compras ausente');
    return;
  }
  const ics = fs.readFileSync(f, 'utf8');
  const eventos = (ics.match(/^BEGIN:VEVENT\r$/gm) || []).length;
  const pagina = fs.readFileSync(path.join(BASE, 'ingressos.html'), 'utf8');
  const html = parque ? constante(pagina, 'UNIVERSAL').main : limparHtmlParaInspecao(pagina);
  const itens = [...html.matchAll(/<li class="ing-item[^>]*>/g)].map(m => m[0]);
  const futuros = itens.filter(i => !/data-aberto/.test(i)).length;
  if (!eventos || eventos !== futuros) {
    aviso(arquivo, eventos + ' lembretes para ' + futuros + ' vendas futuras');
  }
  if (ics.split('\r\n').some(l => Buffer.byteLength(l) > 75)) {
    aviso(arquivo, 'linha com mais de 75 bytes, que alguns calendarios recusam');
  }
  console.log(arquivo + '    ' + eventos + ' lembrete(s)');
}

/* O que o app baixa. Uma soma errada nesta lista faz o celular recusar o arquivo e o download
 * parar no meio; uma pagina fora dela nao abre sem internet. */
function verificarApp() {
  const ler = (arq) => {
    const b = fs.readFileSync(path.join(BASE, arq));
    // o Git publica os textos com LF, qualquer que seja o fim de linha no disco
    return /\.(html|js|css|json|txt|webmanifest)$/.test(arq) ? Buffer.from(b.toString('utf8').replace(/\r\n/g, '\n')) : b;
  };
  const existe = (arq) => fs.existsSync(path.join(BASE, arq));
  const faltam = ['manifest.webmanifest', 'sw.js', 'app/app.js', 'app/mapa.js', 'app/arquivos.json', 'app/mapas/mapas.json'].filter(a => !existe(a));
  if (faltam.length) {
    faltam.forEach(a => aviso(a, 'arquivo do app ausente'));
    return;
  }
  for (const js of ['sw.js', 'app/app.js', 'app/mapa.js']) {
    try { new vm.Script(ler(js).toString('utf8')); } catch (e) { aviso(js, 'nao compila — ' + e.message); }
  }

  const manifesto = JSON.parse(ler('manifest.webmanifest'));
  if (manifesto.start_url !== './' || manifesto.scope !== './' || manifesto.display !== 'standalone') {
    aviso('manifest.webmanifest', 'start_url, scope ou display mudou: o app deixa de abrir em tela cheia');
  }
  const icones = manifesto.icons.concat(...manifesto.shortcuts.map(s => s.icons));
  for (const i of icones) {
    if (!existe(i.src)) { aviso('manifest.webmanifest', 'icone ausente: ' + i.src); continue; }
    const png = fs.readFileSync(path.join(BASE, i.src));
    const medida = png.readUInt32BE(16) + 'x' + png.readUInt32BE(20);
    if (medida !== i.sizes) aviso('manifest.webmanifest', i.src + ' tem ' + medida + ', e o manifesto diz ' + i.sizes);
  }
  for (const s of manifesto.shortcuts) {
    if (!existe(limparHref(s.url))) aviso('manifest.webmanifest', 'atalho para pagina que nao existe: ' + s.url);
  }

  const lista = JSON.parse(ler('app/arquivos.json'));
  const soma = Object.create(null);
  let total = 0;
  for (const grupo of ['paginas', 'fotos', 'mapas']) {
    for (const [arq, versao, bytes] of lista[grupo]) {
      if (!existe(arq)) { aviso('app/arquivos.json', 'arquivo que nao existe: ' + arq); continue; }
      if (arq.startsWith('financeiro/')) aviso('app/arquivos.json', 'o financeiro nao pode ser guardado no aparelho: ' + arq);
      const b = ler(arq);
      soma[arq] = crypto.createHash('sha256').update(b).digest('hex').slice(0, 12);
      if (soma[arq] !== versao || b.length !== bytes) aviso('app/arquivos.json', arq + ' mudou depois da ultima geracao');
      total += bytes;
    }
  }
  const recortes = JSON.parse(ler('app/mapas/mapas.json')).mapas;
  for (const m of recortes) {
    if (soma['app/mapas/' + m.arquivo] !== m.versao) aviso('app/mapas/mapas.json', m.arquivo + ' nao confere com a lista do app');
  }

  for (const arq of paginas) {
    const html = fs.readFileSync(path.join(BASE, arq), 'utf8');
    if (!soma[arq]) aviso(arq, 'pagina fora da lista do app: nao abre sem internet');
    if (!html.includes('<link rel="manifest" href="manifest.webmanifest">')) aviso(arq, 'sem o link para o manifesto do app');
    if (!html.includes('src="app/app.js?v=' + soma['app/app.js'] + '"')) aviso(arq, 'app/app.js ausente ou com versao antiga');
    if (/<(?:script|link)\b[^>]*(?:\ssrc|\srel="stylesheet"[^>]*\shref)="https?:/i.test(html)) {
      aviso(arq, 'script ou estilo de outro site: a pagina quebra sem internet');
    }
    const m = html.match(/window\.JP27_MAPAS=(\{.*?\});<\/script>/);
    if (/^dia-|^mapa\.html$/.test(arq) !== !!m) aviso(arq, 'JP27_MAPAS presente ou ausente fora do esperado');
    if (m) {
      const dados = JSON.parse(m[1]);
      for (const lib of Object.keys(dados.libs)) if (soma[lib] !== dados.libs[lib]) aviso(arq, 'versao antiga de ' + lib);
      if (JSON.stringify(dados.mapas) !== JSON.stringify(recortes)) aviso(arq, 'lista de mapas diferente do app/mapas/mapas.json');
    }
    const fotos = new Set([...html.matchAll(/fotos\/[\w./-]+\.(?:webp|jpg|png)/g)].map(x => x[0])
      .concat([...html.matchAll(/"arq": ?"([^"]+)"/g)].map(x => 'fotos/' + x[1])));
    for (const f of fotos) if (!soma[f]) aviso(arq, 'foto fora da lista do app: ' + f);
  }
  console.log('app              ' + Object.keys(soma).length + ' arquivo(s), ' + (total / 1e6).toFixed(0) + ' MB para guardar no aparelho');
}

/* A agenda que o servico de avisos le no site publicado. Uma data torta aqui vira silencio no
 * celular, e ninguem percebe que a notificacao deixou de sair. */
function verificarAvisos() {
  const ler = (arq) => fs.readFileSync(path.join(BASE, arq), 'utf8');
  const faltam = ['app/avisos.js', 'app/avisos.json', 'app/icones/selo-96.png'].filter(a => !fs.existsSync(path.join(BASE, a)));
  if (faltam.length) {
    faltam.forEach(a => aviso(a, 'arquivo dos avisos ausente'));
    return;
  }
  const codigo = ler('app/avisos.js');
  try { new vm.Script(codigo); } catch (e) { aviso('app/avisos.js', 'nao compila — ' + e.message); }
  const versao = crypto.createHash('sha256').update(codigo.replace(/\r\n/g, '\n')).digest('hex').slice(0, 12);
  for (const arq of paginas) {
    if (!ler(arq).includes('src="app/avisos.js?v=' + versao + '"')) aviso(arq, 'app/avisos.js ausente ou com versao antiga');
  }
  const cartao = ancorasDe('app.html');
  for (const m of codigo.matchAll(/\bel\("(av\w+)"\)/g)) {
    if (m[1] !== 'avConvite' && !cartao.has(m[1])) aviso('app.html', 'falta o elemento #' + m[1] + ' do cartao de avisos');
  }
  if (!ancorasDe('index.html').has('avConvite')) aviso('index.html', 'falta o convite #avConvite');

  const agenda = JSON.parse(ler('app/avisos.json'));
  const chave = Buffer.from(agenda.chave || '', 'base64url');
  if (!/^https:\/\/[\w.-]+$/.test(agenda.servico || '')) aviso('app/avisos.json', 'endereco do servico invalido: ' + agenda.servico);
  if (chave.length !== 65 || chave[0] !== 4) aviso('app/avisos.json', 'chave publica dos avisos invalida');
  if (!ler('index.html').includes('"' + agenda.embarque + '"')) aviso('app/avisos.json', 'embarque diferente da contagem da pagina inicial: ' + agenda.embarque);

  const HORA = /^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$/;
  const vistos = new Set(), comAviso = new Set();
  let anterior = 0;
  for (const a of agenda.avisos) {
    const quando = Date.parse(a.quando), ate = Date.parse(a.ate);
    if (!/^[\w-]{1,32}$/.test(a.id) || !/^[\w-]{1,32}$/.test(a.tag)) aviso('app/avisos.json', 'id ou tag fora do formato: ' + a.id);
    if (vistos.has(a.id)) aviso('app/avisos.json', 'id repetido: ' + a.id);
    vistos.add(a.id);
    if (!HORA.test(a.quando) || !HORA.test(a.ate) || !(quando < ate)) aviso('app/avisos.json', 'horario invalido em ' + a.id);
    if (quando < anterior) aviso('app/avisos.json', 'fora de ordem: ' + a.id);
    anterior = quando;
    if (!['compras', 'contagem'].includes(a.tipo)) aviso('app/avisos.json', 'tipo desconhecido em ' + a.id);
    if (!a.titulo || !a.texto || !a.rotulo) aviso('app/avisos.json', 'aviso sem texto: ' + a.id);
    if (Buffer.byteLength(JSON.stringify(a)) > 3000) aviso('app/avisos.json', 'aviso maior do que o servidor de push aceita: ' + a.id);
    const [pagina, ancora] = a.abrir.split('#');
    if (!fs.existsSync(path.join(BASE, pagina)) || (ancora && !ancorasDe(pagina).has(ancora))) {
      aviso('app/avisos.json', a.id + ' abre um ponto que nao existe: ' + a.abrir);
    }
    if (a.tipo === 'compras') comAviso.add(ancora);
  }
  const itens = [...limparHtmlParaInspecao(ler('ingressos.html')).matchAll(/<li class="ing-item[^>]*>/g)].map(m => m[0]);
  for (const i of itens) {
    const id = (i.match(/\sid="([^"]+)"/) || [])[1];
    if (!/data-aberto/.test(i) && !comAviso.has(id)) aviso('app/avisos.json', 'compra sem aviso: ' + id);
  }
  console.log('app/avisos.json  ' + agenda.avisos.length + ' aviso(s), ' + comAviso.size + ' compra(s)');
}

function verificarNavegacaoUnificada(arq, htmlLimpo) {
  const esperadoAtual = /^dia-\d\d\.html$/.test(arq) ? 'roteiro.html' : arq;

  // 1) Sidebar fixa no desktop
  const sidebar = extrairBlocoTag(
    htmlLimpo,
    /<([a-z0-9]+)\b(?=[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?sidebar(?:\s[^"]*)?"|'(?:[^']*\s)?sidebar(?:\s[^']*)?'|sidebar(?=\s|>)))[^>]*>/i
  );
  if (!sidebar) {
    aviso(arq, 'navegacao unificada ausente: .sidebar nao encontrada');
  } else {
    const linksSidebar = extrairLinks(sidebar).map(l => ({
      limpo: limparHref(l.href).replace(/\\/g, '/'),
      ariaCurrent: l.ariaCurrent,
    }));
    for (const area of AREAS_SIDEBAR) {
      if (!linksSidebar.some(l => l.limpo === area)) {
        aviso(arq, '.sidebar nao contem link para ' + area);
      }
    }
    if (!/<[a-z0-9]+\b[^>]*\bdata-theme-toggle(?:\s|>|=|\/)/i.test(sidebar)) {
      aviso(arq, '.sidebar nao contem controle [data-theme-toggle]');
    }
    if (!/<span\b[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?nav-count(?:\s[^"]*)?"|'(?:[^']*\s)?nav-count(?:\s[^"]*)?'|nav-count(?=\s|>))[^>]*>/i.test(sidebar)) {
      aviso(arq, '.sidebar nao contem contador <span class="nav-count">');
    }
    const ativosSidebar = linksSidebar.filter(l => l.ariaCurrent === 'page');
    if (ativosSidebar.length !== 1 || ativosSidebar[0].limpo !== esperadoAtual) {
      aviso(
        arq,
        '.sidebar deve marcar aria-current="page" apenas em ' + esperadoAtual
          + ' (encontrado: ' + (ativosSidebar.map(a => a.limpo).join(', ') || 'nenhum') + ')'
      );
    }
  }

  // 2) Barra inferior no celular + botao Mais + gaveta #mobile-more-drawer
  const bottomNav = extrairBlocoTag(
    htmlLimpo,
    /<([a-z0-9]+)\b(?=[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?bottom-nav(?:\s[^"]*)?"|'(?:[^']*\s)?bottom-nav(?:\s[^']*)?'|bottom-nav(?=\s|>)))[^>]*>/i
  );
  let linksMobile = [];
  if (!bottomNav) {
    aviso(arq, 'navegacao unificada ausente: .bottom-nav nao encontrada');
  } else {
    const linksBottom = extrairLinks(bottomNav).map(l => ({
      limpo: limparHref(l.href).replace(/\\/g, '/'),
      ariaCurrent: l.ariaCurrent,
    }));
    linksMobile = linksMobile.concat(linksBottom);
    for (const area of AREAS_BOTTOM_NAV) {
      if (!linksBottom.some(l => l.limpo === area)) {
        aviso(arq, '.bottom-nav nao contem link direto para ' + area);
      }
    }
    const moreBtnMatch = bottomNav.match(/<button\b(?=[^>]*\bid\s*=\s*(?:"moreNavBtn"|'moreNavBtn'|moreNavBtn(?=\s|>)))[^>]*>/i);
    if (!moreBtnMatch) {
      aviso(arq, '.bottom-nav nao contem botao #moreNavBtn');
    } else {
      if (!/(?:^|\s)aria-controls\s*=\s*(?:"mobile-more-drawer"|'mobile-more-drawer'|mobile-more-drawer(?=\s|>))/i.test(moreBtnMatch[0])) {
        aviso(arq, '#moreNavBtn deve declarar aria-controls="mobile-more-drawer"');
      }
      if (/(?:^|\s)aria-current\s*=\s*(?:"page"|'page')/i.test(moreBtnMatch[0])) {
        aviso(arq, '#moreNavBtn nao deve receber aria-current="page"');
      }
    }
  }

  const drawer = extrairBlocoTag(
    htmlLimpo,
    /<([a-z0-9]+)\b(?=[^>]*\bid\s*=\s*(?:"mobile-more-drawer"|'mobile-more-drawer'|mobile-more-drawer(?=\s|>)))[^>]*>/i
  );
  if (!drawer) {
    aviso(arq, 'navegacao unificada ausente: #mobile-more-drawer nao encontrado');
  } else {
    const linksDrawer = extrairLinks(drawer).map(l => ({
      limpo: limparHref(l.href).replace(/\\/g, '/'),
      ariaCurrent: l.ariaCurrent,
    }));
    linksMobile = linksMobile.concat(linksDrawer);
    for (const area of AREAS_MORE_DRAWER) {
      if (!linksDrawer.some(l => l.limpo === area)) {
        aviso(arq, '#mobile-more-drawer nao contem link para ' + area);
      }
    }
    if (!/<[a-z0-9]+\b[^>]*\bdata-theme-toggle(?:\s|>|=|\/)/i.test(drawer)) {
      aviso(arq, '#mobile-more-drawer nao contem controle [data-theme-toggle]');
    }
  }

  if (bottomNav && drawer) {
    const ativosMobile = linksMobile.filter(l => l.ariaCurrent === 'page');
    if (ativosMobile.length !== 1 || ativosMobile[0].limpo !== esperadoAtual) {
      aviso(
        arq,
        'navegacao mobile (.bottom-nav/#mobile-more-drawer) deve marcar aria-current="page" apenas em '
          + esperadoAtual + ' (encontrado: ' + (ativosMobile.map(a => a.limpo).join(', ') || 'nenhum') + ')'
      );
    }
  }
}

function verificarReducaoVisual(arq, htmlLimpo) {
  if (/<[a-z0-9]+\b[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?(?:wall|scrim)(?:\s[^"]*)?"|'(?:[^']*\s)?(?:wall|scrim)(?:\s[^']*)?')/i.test(htmlLimpo)
      || /<[a-z0-9]+\b[^>]*\bid\s*=\s*(?:"wall"|'wall')/i.test(htmlLimpo)) {
    aviso(arq, 'elemento de papel de parede obsoleto (.wall/.scrim) ainda presente no HTML');
  }
  for (const m of htmlLimpo.matchAll(/<aside\b([^>]*)>([\s\S]*?)<\/aside>/gi)) {
    const attrs = m[1];
    const corpoAside = m[2];
    if (/(?:^|\s)aria-label\s*=\s*(?:"Datas da viagem"|'Datas da viagem')/i.test(attrs)
        || corpoAside.includes('remarcacao.html')
        || corpoAside.includes('Voos via Doha para os 13 viajantes')) {
      aviso(arq, '<aside> global obsoleto de remarcacao ainda presente no HTML');
    }
  }
}

function verificarEstruturaAtualizada(arq, htmlLimpo) {
  const temTopbar = /<header\b(?=[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?topbar(?:\s[^"]*)?"|'(?:[^']*\s)?topbar(?:\s[^"]*)?'|topbar(?=\s|>)))[^>]*>/i.test(htmlLimpo);
  if (arq === 'index.html') {
    if (temTopbar) {
      aviso(arq, '<header class="topbar"> nao deve estar presente em index.html (preserva o hero de abertura)');
    }
  } else if (!temTopbar) {
    aviso(arq, '<header class="topbar"> obrigatoria ausente no HTML');
  }

  if (arq === 'roteiro.html') {
    if (!/<[a-z0-9]+\b[^>]*\bid\s*=\s*(?:"roteiroTabs"|'roteiroTabs'|roteiroTabs(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'elemento obrigatorio #roteiroTabs ausente em roteiro.html');
    }
    if (!/<[a-z0-9]+\b[^>]*\bclass\s*=\s*(?:"(?:[^"]*\s)?destination-tabs(?:\s[^"]*)?"|'(?:[^']*\s)?destination-tabs(?:\s[^"]*)?'|destination-tabs(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'elemento obrigatorio .destination-tabs ausente em roteiro.html');
    }
    if (!/<[a-z0-9]+\b[^>]*\bid\s*=\s*(?:"planobDisclosure"|'planobDisclosure'|planobDisclosure(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'elemento obrigatorio #planobDisclosure ausente em roteiro.html');
    }
  }

  if (arq === 'logistica.html') {
    if (!/<[a-z0-9]+\b[^>]*\bid\s*=\s*(?:"hospTabs"|'hospTabs'|hospTabs(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'elemento obrigatorio #hospTabs ausente em logistica.html');
    }
  }

  for (const [pagina, id] of [['ingressos.html', 'ingBarra'], ['ingressos.html', 'ingFiltro'], ['seul.html', 'faixas'],
                              ['mapa.html', 'vgCidades'], ['mapa.html', 'vgDias'], ['mapa.html', 'vgMapa'], ['mapa.html', 'vgLista'],
                              ['app.html', 'appCartao'], ['app.html', 'appBarra'], ['app.html', 'instalar']]) {
    if (arq === pagina && !htmlLimpo.includes('id="' + id + '"')) aviso(arq, 'elemento obrigatorio #' + id + ' ausente');
  }

  if (arq === 'preparacao.html') {
    if (!/<[a-z0-9]+\b[^>]*\bid\s*=\s*(?:"prepProgressBar"|'prepProgressBar'|prepProgressBar(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'elemento obrigatorio #prepProgressBar ausente em preparacao.html');
    }
    if (!/<[a-z0-9]+\b[^>]*\brole\s*=\s*(?:"progressbar"|'progressbar'|progressbar(?=\s|>))/i.test(htmlLimpo)) {
      aviso(arq, 'barra de progresso com role="progressbar" ausente em preparacao.html');
    }
  }
}

/* Todas as paginas do site levam o MESMO javascript, mas cada uma recebe so o pedaco de
 * DADOS de que precisa. Quem decide o que roda e o despachante no fim do arquivo:
 * if(el("nums")) montarNums() so dispara na pagina que tem esse elemento. Entao um
 * DADOS.dias.reduce() dentro do montarNums e inofensivo em todas as paginas menos naquela
 * onde ele de fato roda — e la ele nao aparece como erro: derruba a expressao inteira e o
 * bloco some da tela sem dizer nada. Foi assim que os cards de Numeros sumiram. Aqui a
 * gente refaz esse caminho: que funcoes esta pagina dispara, e que campos elas leem.
 * Compilar o script, que era a unica checagem, nunca ia pegar isso. */
function campoDeDadosQueNaoVeio(html) {
  const mD = constante(html, 'DADOS');
  if (!mD || mD.__erro) return [];
  const payload = new Set(Object.keys(mD));

  // corpo de cada funcao nomeada, delimitado por contagem de chaves
  const corpo = Object.create(null);
  for (const m of html.matchAll(/function\s+([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{/g)) {
    let i = m.index + m[0].length - 1, n = 0;
    do {
      if (html[i] === '{') n++;
      else if (html[i] === '}') n--;
      i++;
    } while (n > 0 && i < html.length);
    corpo[m[1]] = html.slice(m.index, i);
  }

  // o despachante: so entra na fila o que tem o elemento correspondente nesta pagina.
  // O corpo do if pode ser uma chamada solta ate o fim da linha ou um bloco entre chaves,
  // e ai so contar chave resolve — regex de bloco engolia os ifs seguintes.
  const fila = [];
  for (const m of html.matchAll(/if\s*\(\s*(?:el|document\.getElementById)\(\s*["']([\w-]+)["']\s*\)\s*\)/g)) {
    if (!html.includes('id="' + m[1] + '"')) continue;
    let i = m.index + m[0].length;
    while (html[i] === ' ' || html[i] === '\t') i++;
    let fim;
    if (html[i] === '{') {
      let n = 0, j = i;
      do {
        if (html[j] === '{') n++;
        else if (html[j] === '}') n--;
        j++;
      } while (n > 0 && j < html.length);
      fim = j;
    } else {
      fim = html.indexOf('\n', i);
      if (fim < 0) fim = html.length;
    }
    for (const c of html.slice(i, fim).matchAll(/([A-Za-z_$][\w$]*)\s*\(/g)) {
      if (corpo[c[1]]) fila.push(c[1]);
    }
  }

  const visto = new Set(), achados = [];
  while (fila.length) {
    const nome = fila.shift();
    if (visto.has(nome)) continue;
    visto.add(nome);
    // so o acesso encadeado quebra: DADOS.x.y estoura se x nao veio, DADOS.x sozinho nao
    for (const g of corpo[nome].matchAll(/DADOS\.([A-Za-z_$][\w$]*)\s*\./g)) {
      if (!payload.has(g[1]) && !achados.some(a => a.campo === g[1] && a.onde === nome)) {
        achados.push({ campo: g[1], onde: nome });
      }
    }
    for (const c of corpo[nome].matchAll(/([A-Za-z_$][\w$]*)\s*\(/g)) if (corpo[c[1]]) fila.push(c[1]);
  }

  // Alem do rastro por if(el(...)), verifica codigo de nivel superior (fora de funcoes nomeadas)
  for (const ms of html.matchAll(/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/gi)) {
    const semFuncs = removerFuncoesNomeadas(removerComentariosJs(ms[1]))
      .replace(/const\s+DADOS\s*=\s*\{[^\n]*?\};[ \t]*(?:\n|$)/, '');
    for (const g of semFuncs.matchAll(/DADOS\.([A-Za-z_$][\w$]*)\s*\./g)) {
      if (!payload.has(g[1]) && !achados.some(a => a.campo === g[1] && a.onde === '(escopo global)')) {
        achados.push({ campo: g[1], onde: '(escopo global)' });
      }
    }
  }

  return achados;
}

/* Por do sol em minutos do dia, na hora do Japao (formula da NOAA, erro de 1 a 2 minutos). */
function porDoSol(data, lat, lng) {
  const [ano, mes, dia] = data.split('-').map(Number);
  const n = Math.round((Date.UTC(ano, mes - 1, dia) - Date.UTC(ano, 0, 1)) / 864e5);
  const g = 2 * Math.PI / 365 * n, r = Math.PI / 180;
  const eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g)
    - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g)
    - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g)
    - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const arco = Math.acos(Math.cos(90.833 * r) / (Math.cos(lat * r) * Math.cos(decl))
    - Math.tan(lat * r) * Math.tan(decl)) / r;
  return 720 - 4 * (lng - arco) - eq + 540;
}

/* A foto promete o que a pessoa vai ver: visita de manha com foto de noite engana quem le.
 * A luz vem de fotos/cartoes.json; sem ela, a foto e de dia. Devolve o erro ou ''. */
const LUZES = ['dia', 'tarde', 'noite', 'interna'];
function luzErrada(luz, p, data) {
  if (!LUZES.includes(luz)) return 'luz desconhecida (' + luz + ')';
  if (luz === 'interna' || !p.hora) return '';
  const min = h => { const [a, b] = h.split(':').map(Number); return a * 60 + b; };
  const ini = min(p.hora), fim = p.fim ? min(p.fim) : ini, sol = porDoSol(data, p.lat, p.lng);
  if (luz === 'dia') return ini <= sol - 20 ? '' : 'foto de dia';
  if (luz === 'noite') return fim >= sol + 30 ? '' : 'foto de noite';
  return fim >= sol - 75 && ini <= sol + 40 ? '' : 'foto de por do sol';
}

function verificarFotos(arq, data, geo, fotos) {
  const relogio = m => Math.floor(m / 60) + 'h' + String(Math.floor(m % 60)).padStart(2, '0');
  // os mesmos cards que o dia_template.html desenha
  const cards = geo.paradas.filter(p => (p.tipo !== 'estacao' || p.ai != null)
    && !((p.id === 'base' || p.id === 'fim') && p.ai == null));
  for (const p of cards) {
    const nome = p.id + ' (' + (p.ativ || p.nome) + ')', f = fotos[p.id];
    if (p.galeria) {
      if (f || !/^https:\/\/[^/\s]+\/\S+$/.test(p.galeria)) aviso(arq, 'revise a galeria oficial de ' + nome);
      continue;
    }
    if (!f) {
      aviso(arq, 'card sem foto: ' + nome);
      continue;
    }
    const erro = luzErrada(f.luz || 'dia', p, data);
    if (erro) {
      aviso(arq, erro + ' em ' + nome + ', das ' + p.hora + ' as ' + (p.fim || p.hora)
        + ', com por do sol as ' + relogio(porDoSol(data, p.lat, p.lng)));
    }
  }
  (geo.alternativas || []).forEach((a, i) => {
    if (a.galeria && !fotos['alt' + i] && /^https:\/\/[^/\s]+\/\S+$/.test(a.galeria)) return;
    if (a.ponto && !fotos['alt' + i]) {
      aviso(arq, 'falta foto própria para o ponto ' + a.ponto.nome);
    } else if (!fotos['alt' + i] && !(a.refs || []).some(r => fotos[r])) {
      aviso(arq, 'alternativa sem foto: ' + a.titulo);
    }
  });
  return cards.length;
}

/* O ritmo do dia. Um bloco maior que a visita, uma hora sem programa, um trajeto que nao cabe
 * entre duas paradas ou um dia sem refeicao: o mapa e os cartoes continuam certos, e so quem
 * segue o relogio percebe. O que foge da regra de proposito esta em RITMO, com o motivo. */
const VISITA_MAX = 150, VAZIO_MAX = 25, FOLGA_DURACAO = 25;
const RITMO = {
  '2027-03-17/ed': 'lutas do torneio de março, das 14h30 às 18h',
  '2027-03-24/p3': 'Fantasy Springs, dia inteiro no parque',
  '2027-03-24/p2': 'a duracao do cartao e a do dia inteiro no parque',
  '2027-03-24/pt': 'demais areas da DisneySea, dia inteiro no parque',
  '2027-03-24/p4': 'a duracao do cartao inclui o metro',
  '2027-03-24/fim': 'saida do parque com a multidao',
  '2027-03-25/hp': 'percurso do estudio, de 3 a 4 horas, mais a loja',
  '2027-03-27/p5': 'compras em Ginza no horário liberado ao tirar uma visita',
  '2027-03-28/p4': 'Akihabara, quatro horas pedidas pelo grupo',
  '2027-03-18/p2': 'o trecho de trem ja esta dentro do bloco',
  '2027-03-20/p7': 'margem para a hora marcada do teamLab',
  '2027-03-22/p1': 'cafe da manha comprado na estacao antes do Shinkansen',
  '2027-03-30/p2': 'ekiben e embarque na Estacao de Toquio',
  '2027-04-01/fim': 'alfandega, check-in e embarque do voo',
  '2027-03-15/almoco': 'o grupo pousa as 16h25',
  '2027-04-01/jantar': 'servido a bordo',
};

function verificarRitmo(arq, data, geo, atividades) {
  const minutos = h => { const [a, b] = h.split(':').map(Number); return a * 60 + b; };
  const relogio = m => Math.floor(m / 60) + 'h' + String(m % 60).padStart(2, '0');
  const nome = p => p.id + ' (' + (p.ativ || p.nome) + ')';
  const livre = p => (data + '/' + (p.id || p)) in RITMO;
  const paradas = Object.fromEntries(geo.paradas.map(p => [p.id, p]));
  const horas = geo.paradas.filter(p => /^\d\d:\d\d$/.test(p.hora || ''));

  for (const p of horas) {
    if (!p.fim) continue;
    const dura = minutos(p.fim) - minutos(p.hora);
    if (dura <= 0) aviso(arq, 'termina antes de comecar: ' + nome(p));
    if (!p.sai && dura > VISITA_MAX && !livre(p)) aviso(arq, 'visita de ' + relogio(dura) + ' em ' + nome(p));
    // a duracao escrita no cartao tem que ser a do bloco
    const texto = ((atividades.find(a => a.nome === p.ativ) || {}).duracao || '').match(/^(?:(\d+)h(\d\d)?|(\d+) min)/);
    if (texto && !livre(p)) {
      const dita = texto[3] ? +texto[3] : texto[1] * 60 + +(texto[2] || 0);
      if (Math.abs(dita - dura) > FOLGA_DURACAO) aviso(arq, 'bloco de ' + relogio(dura) + ' com duracao de ' + relogio(dita) + ' em ' + nome(p));
    }
  }

  // o relogio anda com as pernas; dentro de um trem ou onibus com bloco proprio, o tempo e o do bloco
  let pronto = null, trajeto = 0, embarcado = null;
  const chegar = p => {
    if (!/^\d\d:\d\d$/.test(p.hora || '') || p.tipo === 'estacao') return;
    if (pronto != null) {
      const sobra = minutos(p.hora) - pronto - trajeto;
      if (sobra < -3) aviso(arq, 'faltam ' + -sobra + ' min para o trajeto ate ' + nome(p));
      if (sobra > VAZIO_MAX && !livre(p)) aviso(arq, sobra + ' min vazios antes de ' + nome(p));
    }
    pronto = minutos(p.fim || p.hora);
    trajeto = 0;
  };
  // O check-out pode ocupar o primeiro bloco no mesmo prédio da partida.
  const inicio = geo.pernas[0] && paradas[geo.pernas[0].de];
  if (geo.paradas.length) chegar(inicio?.fim && inicio.hora === geo.paradas[0].hora ? inicio : geo.paradas[0]);
  for (const g of geo.pernas) {
    const de = paradas[g.de], para = paradas[g.para];
    if (!de || !para) continue;
    if (de.sai) embarcado = de.sai;
    if (!embarcado) trajeto += g.min || 0;
    if (g.para === embarcado) embarcado = null;
    if (!embarcado) chegar(para);
  }

  const come = (a, b) => horas.some(p => (p.tipo === 'comida' || (p.comidas || []).length || /almo[cç]o|jantar/i.test(p.ativ || p.nome || ''))
    && minutos(p.hora) < b && minutos(p.fim || p.hora) > a);
  if (!come(11 * 60, 14 * 60 + 30) && !livre('almoco')) aviso(arq, 'dia sem almoco');
  if (!come(17 * 60 + 30, 21 * 60) && !livre('jantar')) aviso(arq, 'dia sem jantar');
}

// Os três catálogos têm as mesmas combinações. Cada dia usa os mesmos trechos
// e a mesma ordem de visitas no celular e no mapa geral, inclusive sem internet.
const escolhasMapa = constante(fs.readFileSync(path.join(BASE, 'mapa.html'), 'utf8'), 'ESCOLHAS');
const escolhasResumo = constante(fs.readFileSync(path.join(BASE, 'roteiro.html'), 'utf8'), 'ESCOLHAS');
let totalProgramas = 0;
function verificarEscolhas(arq, html, dia) {
  const opcoes = constante(html, 'ESCOLHAS');
  const numero = Number(arq.slice(4, 6));
  if (!opcoes?.[numero]) return aviso(arq, 'faltam as escolhas do dia');
  for (const [k, c] of Object.entries(opcoes)) {
    const textos = [...c.opcoes, ...c.banco, ...Object.values(c.planos)];
    for (const item of textos) {
      const campos = [item.nome, item.ativ, item.titulo, item.resumo, item.obs, item.terreno,
        item.alerta, item.texto, item.desc, item.must, item.comidas, item.compras];
      if (campos.flat().some(t => typeof t === 'string' && /\bpausas?\b/i.test(t))) {
        aviso(arq, 'use o nome do lugar e descreva o passeio em ' + (item.nome || item.titulo || item.id || k));
      }
    }
    const m = escolhasMapa?.[k], resumo = escolhasResumo?.[k];
    if (!m || !resumo || !c.planos['']) {
      aviso(arq, 'falta o programa do dia ' + k);
      continue;
    }
    for (const o of c.opcoes) {
      if (!c.planos[o.id]) aviso(arq, 'opção sem trajeto: ' + o.id);
    }
    for (const [id, p] of Object.entries(c.planos)) {
      const onde = arq + ' ' + k + '.' + (id || 'base');
      const mapa = m.planos[id];
      if (!mapa || p.titulo !== mapa.titulo || p.titulo !== resumo.planos[id]?.titulo) {
        aviso(onde, 'programa diferente entre roteiro, dia e mapa');
        continue;
      }
      const ler = i => c.banco[i];
      const paradas = p.p.map(ler), pernas = p.l.map(ler), atividades = p.a.map(ler);
      if (dia.data === '2027-03-16') {
        const santuario = paradas.findIndex(x => x.id === 'p2' && x.ativ?.includes('Namba Yasaka'));
        if (santuario < 0 || santuario >= paradas.findIndex(x => x.id === 'p1')) {
          aviso(onde, 'o grupo visita o Namba Yasaka antes do Kuromon');
        }
      }
      if (dia.data === '2027-03-17') {
        const outro = id.split('.').includes('kaminari');
        const sm = paradas.filter(x => /\bsum[oô](?:\s|$)/i.test(x.ativ));
        const compra = ler(p.c).sm || [];
        const originais = constante(html, 'FOTOS');
        const foto = ler(p.f.sm) || originais.sm;
        const noMapa = mapa.paradas.map(i => m.banco[i]).find(x => x.id === 'sm')?.foto;
        const casa = outro ? '7784' : '7890';
        if (!foto?.externa?.startsWith('https://images.japanticket.com/shop/' + casa + '/product/') ||
            foto.externa !== noMapa?.externa || foto.arq !== noMapa?.arq || !foto.apoio?.nota ||
            !originais.alt0?.externa || originais.alt0.externa === originais.sm?.externa ||
            (outro && foto.externa !== originais.alt0.externa))
          aviso(onde, 'confira as fotos do sumô no cartão e nos mapas');
        if (sm.length !== 1 || sm[0].id !== 'sm' || !sm[0].ativ.includes(outro ? 'Kaminari' : 'Osaka Sumo Shinsekai') ||
            compra.length !== 1 || !compra[0].antes || compra[0].nome !== sm[0].ativ || compra[0].hora !== (outro ? '16:00' : '18:00') ||
            paradas.find(x => x.id === 'p3')?.hora !== (outro ? '18:00' : '19:15') || paradas.some(x => x.id === 'jan') === outro)
          aviso(onde, 'confira o sumô, a compra e o jantar em Shinsekai');
      }
      const visitas = conferirNumeros(onde, paradas);
      if (resumo.planos[id].visitas.length !== visitas) aviso(onde, 'faltam visitas no resumo do roteiro');
      const ids = new Set(paradas.map(x => x.id));
      const exibidas = mapa.paradas.map(i => m.banco[i]);
      const estacoes = new Set(mapa.estacoes.map(i => m.banco[i][0]));
      const lista = paradas.filter(x => !estacoes.has(x.id));
      if (ids.size !== paradas.length || exibidas.length !== lista.length || exibidas.some((x,i) =>
          x.id !== lista[i].id || x.n !== lista[i].n || x.lat !== lista[i].lat || x.lng !== lista[i].lng)) aviso(onde, 'pinos divergentes');
      if (mapa.pernas.length !== pernas.length || pernas.some((l, i) => {
        const [a, b] = m.banco[mapa.pernas[i]];
        return a !== l.de || b !== l.para || !ids.has(a) || !ids.has(b);
      })) aviso(onde, 'percurso incompleto');
      if (paradas.some(x => x.ativ && x.ativ !== atividades[x.ai]?.nome)) aviso(onde, 'atividade trocada');
      if (Object.keys(ler(p.c)).some(x => !ids.has(x))) aviso(onde, 'reserva sem parada');
      for (const o of c.opcoes.filter(o => id.split('.').includes(o.id))) {
        if (o.alt?.some(i => ler(p.op[i])?.ponto)) aviso(onde, 'pino repetido da opção ativa');
      }
      verificarRitmo(onde, dia.data, {paradas, pernas}, atividades);
      totalProgramas++;
    }
  }
}

for (const arq of paginas) {
  const html = fs.readFileSync(path.join(BASE, arq), 'utf8');
  const htmlLimpo = limparHtmlParaInspecao(html);

  // 1) o JavaScript embutido compila e nao usa fetch()?
  const scripts = [...html.matchAll(/<script(?![^>]*src=)[^>]*>([\s\S]*?)<\/script>/g)];
  scripts.forEach((m, i) => {
    try {
      new vm.Script(m[1]);
    } catch (e) {
      aviso(arq, 'script ' + i + ' nao compila — ' + e.message);
    }
    const jsLimpo = removerComentariosJs(m[1]);
    if (/\bfetch\s*\(/.test(jsLimpo)) {
      aviso(arq, 'script ' + i + ' contem chamada fetch(), proibida para funcionamento offline/file://');
    }
    for (const obs of OBSOLETAS) {
      const reObs = new RegExp('["\'](?:[^"\'\\\\]*\\/)?' + obs.replace('.', '\\.') + '(?:[#?][^"\'\\\\]*)?["\']', 'i');
      if (reObs.test(jsLimpo)) {
        aviso(arq, 'script ' + i + ' referencia pagina obsoleta: ' + obs);
      }
    }
  });

  // 2) nada de bastidor, nome pessoal ou referencia sazonal de dezembro/Natal
  for (const termo of ['"motivo"', '"ajustes"', '"ajuste"', 'Rogerio', 'Rogério',
                       'Gilson', 'Thiago', 'rogeriof86', 'você anotou', 'sua lista']) {
    if (html.includes(termo)) aviso(arq, 'texto que nao devia estar publicado: ' + termo);
  }
  const htmlSemBase64 = html.replace(/data:image\/[a-z0-9.+-]+;base64,[A-Za-z0-9+/=]+/gi, '');
  // Inclui o programa padrão, as alternativas e o plano com a Universal.
  if (/^(?:dia-\d\d|mapa)\.html$/.test(arq)) {
    const antigo = htmlSemBase64.match(/"bebe"\s*:|vgCarrinho|cangurus?|carrinho (?:ok|com esforço|c\/ esforço)|fraldários?|trocador(?:es)?|trocar (?:os bebês|fraldas)/i);
    if (antigo) aviso(arq, 'Revise a orientação sobre bebês em “' + antigo[0] + '”.');
  }
  for (const item of SAZONAL_PROIBIDO) {
    if (item.re.test(htmlSemBase64)) {
      aviso(arq, 'referencia sazonal/indevida encontrada no HTML: ' + item.rotulo);
    }
  }
  if (/\bon[a-z]+\s*=\s*(?:"[^"]*\bfetch\s*\(|'[^']*\bfetch\s*\()/i.test(htmlLimpo)) {
    aviso(arq, 'atributo de evento inline contem chamada fetch(), proibida para funcionamento offline/file://');
  }

  // 2b) reducao visual, integridade de links internos, navegacao unificada e estruturas da atualizacao
  verificarReducaoVisual(arq, htmlLimpo);
  verificarLinks(arq, htmlLimpo, BASE);
  verificarAncoras(arq, html);
  verificarNavegacaoUnificada(arq, htmlLimpo);
  verificarEstruturaAtualizada(arq, htmlLimpo);

  if (PAGINAS_SITE.includes(arq)) {
    for (const f of campoDeDadosQueNaoVeio(html)) {
      const ondeFmt = f.onde.startsWith('(') ? f.onde : f.onde + '()';
      aviso(arq, 'o codigo que roda aqui le DADOS.' + f.campo + ', que nao esta no payload '
        + 'desta pagina — ' + ondeFmt + ' quebra e leva o bloco inteiro junto');
    }
    console.log(arq.padEnd(16) + ' ' + scripts.length + ' script(s), '
      + (html.length / 1024).toFixed(0) + ' KB');
    continue;
  }

  // 3) o mapa fecha?
  const geo = constante(html, 'GEO');
  const fotos = constante(html, 'FOTOS') || {};
  if (!geo || geo.__erro) {
    aviso(arq, 'GEO ilegivel — ' + (geo ? geo.__erro : 'nao encontrado'));
    continue;
  }

  const dia = constante(html, 'DIA') || {};
  verificarDia(arq, geo, fotos, dia);
  verificarEscolhas(arq, html, dia);
  if (['2027-03-30', '2027-03-31'].includes(dia.data)) {
    const plano = constante(html, 'UNIVERSAL');
    if (!plano?.geo || plano.dia?.data !== dia.data) aviso(arq, 'falta o dia com a Universal');
    else verificarDia(arq + ' (Universal)', plano.geo, plano.fotos, plano.dia);
  }
}

console.log('roteiros         ' + totalProgramas + ' combinações conferidas nos dias e no mapa');
function verificarDia(arq, geo, fotos, dia) {
  const ids = new Set(geo.paradas.map(p => p.id));
  if (ids.size !== geo.paradas.length) aviso(arq, 'duas paradas com o mesmo identificador');
  for (const id of Object.keys(dia.compras || {})) {
    if (!ids.has(id)) aviso(arq, 'compra sem parada: ' + id);
  }
  for (const g of geo.pernas) {
    for (const lado of ['de', 'para']) {
      if (!ids.has(g[lado])) aviso(arq, 'perna aponta para parada inexistente: ' + g[lado]);
    }
  }

  // Um digito trocado numa coordenada nao quebra nada: o pino so aparece longe, e
  // ninguem repara. Mas a distancia em linha reta entre duas paradas nunca pode
  // passar o km declarado da perna, que segue rua e portanto e sempre maior.
  const porId = Object.fromEntries(geo.paradas.map(p => [p.id, p]));
  const reta = (a, b) => {
    const R = 6371, r = Math.PI / 180;
    const dLat = (b.lat - a.lat) * r, dLng = (b.lng - a.lng) * r;
    const h = Math.sin(dLat / 2) ** 2
      + Math.cos(a.lat * r) * Math.cos(b.lat * r) * Math.sin(dLng / 2) ** 2;
    return 2 * R * Math.asin(Math.sqrt(h));
  };
  for (const g of geo.pernas) {
    const a = porId[g.de], b = porId[g.para];
    if (!a || !b || typeof g.km !== 'number') continue;
    const d = reta(a, b);
    if (d > g.km * 1.15 + 0.6) {
      aviso(arq, 'perna ' + g.de + '->' + g.para + ' diz ' + g.km
        + ' km mas as coordenadas estao a ' + d.toFixed(1) + ' km em linha reta');
    }
    if (a.lat < 24 || a.lat > 46 || a.lng < 122 || a.lng > 146) {
      aviso(arq, 'parada ' + a.id + ' esta fora do Japao: ' + a.lat + ',' + a.lng);
    }
  }

  for (const a of geo.alternativas || []) {
    if (!a.refs && !a.ponto) aviso(arq, 'alternativa sem destino: ' + a.titulo);
    for (const r of a.refs || []) {
      if (!ids.has(r)) aviso(arq, 'alternativa aponta para parada inexistente: ' + r);
    }
  }

  // duas paradas do mesmo dia com a mesma foto ficam esquisitas na pagina
  const arqs = Object.values(fotos).map(x => x.arq);
  const dup = arqs.filter((a, i) => arqs.indexOf(a) !== i);
  if (dup.length) aviso(arq, 'foto repetida no mesmo dia: ' + [...new Set(dup)].join(', '));

  // todo card tem foto, e a luz dela combina com a hora da visita
  const cards = verificarFotos(arq, dia.data, geo, fotos);
  verificarRitmo(arq, dia.data, geo, dia.atividades || []);

  const reais = conferirNumeros(arq, geo.paradas);

  console.log(arq.padEnd(13) + ' paradas=' + String(geo.paradas.length).padEnd(3)
    + ' numeradas=' + String(reais).padEnd(2)
    + ' pernas=' + String(geo.pernas.length).padEnd(3)
    + ' alternativas=' + String((geo.alternativas || []).length).padEnd(2)
    + ' cards=' + String(cards).padEnd(3) + ' fotos=' + arqs.length);
}

verificarAgenda();
verificarAgenda(true);
verificarMapaDaViagem();
verificarMapaDaViagem(true);
verificarApp();
verificarAvisos();

// 4) integridade de links e retorno de financeiro/index.html -> ../index.html
const finPath = path.join(BASE, 'financeiro', 'index.html');
if (!fs.existsSync(finPath)) {
  aviso('financeiro/index.html', 'arquivo nao encontrado');
} else {
  const finHtml = fs.readFileSync(finPath, 'utf8');
  const linksFin = verificarLinks(
    'financeiro/index.html',
    limparHtmlParaInspecao(finHtml),
    path.dirname(finPath)
  );
  const temVolta = linksFin.some(
    l => l.limpo === '../index.html' && l.destino === path.join(BASE, 'index.html')
  );
  if (!temVolta) {
    aviso('financeiro/index.html', 'nenhum link valido de retorno para ../index.html encontrado');
  }
  console.log('financeiro/index.html ' + linksFin.length + ' link(s) interno(s) verificado(s)');
}

console.log(problemas ? '\n' + problemas + ' problema(s)' : '\nnada a apontar');
process.exit(problemas ? 1 : 0);
