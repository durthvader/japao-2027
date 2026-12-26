/* ==========================================================================
   Japão 2027 — service worker
   Guarda o site no aparelho e responde quando falta internet.

   O que baixar vem de app/arquivos.json, que o gerar_site.py escreve com a soma
   de verificação de cada arquivo. As páginas (app/app.js) mandam as mensagens
   "baixar", "estado" e "apagar"; daqui saem os avisos de progresso.

   Páginas: rede primeiro, para ninguém ler um horário antigo. O que está guardado
   entra quando a rede falta ou demora e nos 5 minutos seguintes a uma conferência.
   Fotos, bibliotecas e mapas: o guardado primeiro. O financeiro fica fora.

   No fim, os avisos: mostra o que o serviço manda e abre a página ao toque.
   ========================================================================== */
'use strict';

const RAIZ = new URL('./', self.location).href;
const LISTA = 'app/arquivos.json';
const ANOTACAO = 'app/guardado.json';          // endereço interno: não existe no servidor
const GRUPOS = ['paginas', 'fotos', 'mapas'];
const NOMES = { paginas: 'jp27-paginas', fotos: 'jp27-fotos', mapas: 'jp27-mapas' };
const ESPERA = 2500;                           // ms até usar a página guardada
const TREGUA = 60000;                          // depois de uma espera, 1 min sem tentar de novo
const FRESCO = 300000;                         // conferido há menos de 5 min, o guardado vale sem perguntar

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (ev) => ev.waitUntil(self.clients.claim()));

/* ---------- respostas ---------- */
async function guardado(grupo, arq) {
  return (await caches.open(NOMES[grupo])).match(RAIZ + arq);
}

function semInternet(titulo, texto) {
  return new Response(`<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>${titulo}</title><style>
:root{color-scheme:light dark}body{margin:0;min-height:100vh;display:grid;place-content:center;gap:10px;padding:24px;box-sizing:border-box;
background:#f6f5f0;color:#253b36;font:16px/1.55 "Segoe UI",system-ui,sans-serif}h1{font-size:23px;margin:0}p{margin:0;max-width:42ch}
a{color:#204e46;font-weight:700;padding:10px 0}@media(prefers-color-scheme:dark){body{background:#172622;color:#f0f2e9}a{color:#bcdbc4}}
</style></head><body><h1>${titulo}</h1><p>${texto}</p><a href="${RAIZ}index.html">Voltar ao início do roteiro</a></body></html>`,
  { status: 503, headers: { 'Content-Type': 'text/html; charset=utf-8' } });
}

let treguaAte = 0, frescoAte = 0;

async function pagina(req, arq) {
  const salva = await guardado('paginas', arq);
  const recarregou = req.cache === 'no-cache' || req.cache === 'reload';
  if (salva && (self.navigator.onLine === false || Date.now() < treguaAte || (Date.now() < frescoAte && !recarregou))) return salva;
  const rede = fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' })
    .then((r) => (r.redirected ? Response.redirect(r.url) : r.status < 500 ? r : null), () => null);
  if (!salva) {
    return (await rede) || semInternet('Sem internet',
      'Esta página ainda não está guardada neste aparelho. Conecte-se e abra de novo.');
  }
  const r = await Promise.race([rede, new Promise((ok) => setTimeout(ok, ESPERA, null))]);
  if (r) return r;
  treguaAte = Date.now() + TREGUA;
  return salva;
}

async function arquivo(req, arq, versao) {
  const salvo = await guardado(arq.startsWith('fotos/') ? 'fotos' : 'paginas', arq);
  if (salvo && (!versao || salvo.headers.get('x-jp27') === versao)) return salvo;
  try {
    const r = await fetch(req);
    return r.ok || !salvo ? r : salvo;
  } catch (e) {
    if (salvo) return salvo;
    throw e;
  }
}

self.addEventListener('fetch', (ev) => {
  const req = ev.request;
  if (req.method !== 'GET' || !req.url.startsWith(RAIZ)) return;
  const url = new URL(req.url);
  const arq = decodeURI(url.href.slice(RAIZ.length).split(/[?#]/)[0]) || 'index.html';
  if (arq.startsWith('financeiro/')) {
    if (req.mode === 'navigate') {
      ev.respondWith(fetch(req).catch(() => semInternet('O financeiro precisa de internet',
        'Os lançamentos ficam em um serviço com senha e não são guardados no aparelho.')));
    }
    return;
  }
  // os mapas são lidos em pedaços por app/mapa.js, que procura primeiro o arquivo guardado
  if (arq === LISTA || arq.startsWith('app/mapas/')) return;
  ev.respondWith(req.mode === 'navigate' ? pagina(req, arq) : arquivo(req, arq, url.searchParams.get('v')));
});

/* ---------- download ---------- */
async function lerLista(daRede) {
  const c = await caches.open(NOMES.paginas);
  if (!daRede) {
    const g = await c.match(RAIZ + LISTA);
    return g ? g.json() : null;
  }
  const r = await fetch(RAIZ + LISTA, { cache: 'no-store' });
  if (!r.ok) throw new Error('lista: ' + r.status);
  const texto = await r.text(), lista = JSON.parse(texto);
  await c.put(RAIZ + LISTA, new Response(texto, { headers: { 'Content-Type': 'application/json' } }));
  return lista;
}

/* Quais arquivos da lista já estão no aparelho, na versão certa. */
async function conferir(lista) {
  const tem = new Set();
  await Promise.all(GRUPOS.map(async (g) => {
    const c = await caches.open(NOMES[g]);
    await Promise.all(lista[g].map(async ([arq, versao]) => {
      const r = await c.match(RAIZ + arq);
      if (r && r.headers.get('x-jp27') === versao) tem.add(arq);
    }));
  }));
  return tem;
}

/* Quando foi a última conferência e se o aparelho já teve tudo. */
async function lerNota() {
  const r = await guardado('paginas', ANOTACAO);
  return r ? r.json() : {};
}

let corte = null;            // AbortController da rodada em curso
let emCurso = null;          // promessa da rodada em curso
let pedido = new Set();      // grupos pedidos enquanto outra rodada corre
let parcial = {};            // bytes já recebidos dos arquivos que estão descendo
let posse = null;            // o que já está no aparelho, durante uma rodada
let erro = '';

async function estado() {
  const lista = await lerLista(false).catch(() => null);
  if (!lista) return { jp27: 'estado', baixando: !!emCurso, erro, grupos: [], feito: 0, total: 0, quando: '', jaCompleto: false };
  const tem = posse || await conferir(lista);
  const nota = await lerNota();
  let feito = 0, total = 0;
  const grupos = GRUPOS.map((id) => {
    const partes = lista[id].map(([arq, , bytes, nome]) => ({
      arq, nome: nome || '', bytes, feito: tem.has(arq) ? bytes : Math.min(bytes, parcial[arq] || 0), pronto: tem.has(arq)
    }));
    const g = { id, bytes: 0, feito: 0, pronto: partes.every((p) => p.pronto) };
    partes.forEach((p) => { g.bytes += p.bytes; g.feito += p.feito; });
    if (id === 'mapas') g.partes = partes;
    feito += g.feito; total += g.bytes;
    return g;
  });
  return { jp27: 'estado', baixando: !!emCurso, erro, grupos, feito, total, quando: nota.quando || '', jaCompleto: !!nota.completo };
}

async function contar(msg) {
  for (const janela of await self.clients.matchAll({ type: 'window', includeUncontrolled: true })) {
    if (janela.url.startsWith(RAIZ)) janela.postMessage(msg);
  }
}

let ultimoAviso = 0, avisoMarcado = null;
async function avisar(agora) {
  if (!agora && Date.now() - ultimoAviso < 300) {
    if (!avisoMarcado) avisoMarcado = setTimeout(() => { avisoMarcado = null; avisar(true); }, 320);
    return;
  }
  ultimoAviso = Date.now();
  await contar(await estado());
}

async function baixarArquivo(grupo, [arq, versao], sinal) {
  const r = await fetch(RAIZ + arq + '?v=' + versao, { cache: 'no-store', signal: sinal });
  if (!r.ok) throw new Error(arq + ': ' + r.status);
  const partes = [];
  parcial[arq] = 0;
  if (r.body && r.body.getReader) {
    const leitor = r.body.getReader();
    for (;;) {
      const { done, value } = await leitor.read();
      if (done) break;
      partes.push(value);
      parcial[arq] += value.length;
      avisar();
    }
  } else {
    partes.push(await r.arrayBuffer());
  }
  const blob = new Blob(partes, { type: r.headers.get('Content-Type') || '' });
  const soma = new Uint8Array(await crypto.subtle.digest('SHA-256', await blob.arrayBuffer()));
  const lida = Array.from(soma.slice(0, 6), (n) => n.toString(16).padStart(2, '0')).join('');
  // enquanto uma publicação se espalha, o servidor ainda pode entregar o arquivo anterior
  if (lida !== versao) throw new Error('versao');
  await (await caches.open(NOMES[grupo])).put(RAIZ + arq, new Response(blob, {
    headers: { 'Content-Type': blob.type, 'Content-Length': String(blob.size), 'x-jp27': versao }
  }));
  if (posse) posse.add(arq);
}

async function rodada(grupos) {
  erro = '';
  parcial = {};
  corte = new AbortController();
  const sinal = corte.signal;
  let lista;
  try { lista = await lerLista(true); } catch (e) { erro = 'rede'; return; }
  posse = await conferir(lista);
  let parar = false;                           // sem rede ou sem espaço, a rodada acaba; a página pede outra
  for (const g of grupos) {
    const fila = lista[g].filter(([arq]) => !posse.has(arq));
    const trabalhar = async () => {
      while (fila.length && !sinal.aborted && !parar) {
        const item = fila.shift();
        for (let tentativa = 0; ; tentativa++) {
          try { await baixarArquivo(g, item, sinal); break; } catch (e) {
            delete parcial[item[0]];
            if (sinal.aborted) return;
            if (e.name === 'QuotaExceededError') { erro = 'espaco'; parar = true; return; }
            if (e.message === 'versao') { erro = erro || 'versao'; break; }
            if (tentativa < 2 && !parar && self.navigator.onLine !== false) {
              await new Promise((ok) => setTimeout(ok, 800 * (tentativa + 1)));
              continue;
            }
            erro = 'rede';
            if (e instanceof TypeError) { parar = true; return; }   // TypeError: a rede não respondeu
            break;
          }
        }
        delete parcial[item[0]];
        avisar();
      }
    };
    await Promise.all(Array.from({ length: g === 'mapas' ? 2 : 5 }, trabalhar));
    if (sinal.aborted || parar) return;
  }
  if (erro) return;
  // tira do aparelho o que saiu do site
  for (const g of GRUPOS) {
    const c = await caches.open(NOMES[g]);
    const vale = new Set(lista[g].map(([arq]) => RAIZ + arq).concat(RAIZ + LISTA, RAIZ + ANOTACAO));
    for (const r of await c.keys()) if (!vale.has(r.url)) await c.delete(r);
  }
  const completo = GRUPOS.every((g) => lista[g].every(([arq]) => posse.has(arq))) || !!(await lerNota()).completo;
  await (await caches.open(NOMES.paginas)).put(RAIZ + ANOTACAO,
    new Response(JSON.stringify({ quando: new Date().toISOString(), completo }), { headers: { 'Content-Type': 'application/json' } }));
  frescoAte = Date.now() + FRESCO;
}

function baixar(grupos) {
  grupos.forEach((g) => { if (NOMES[g]) pedido.add(g); });
  if (!emCurso) {
    emCurso = (async () => {
      while (pedido.size) {
        const agora = GRUPOS.filter((g) => pedido.has(g));
        pedido.clear();
        await rodada(agora);
      }
    })().catch(() => { erro = erro || 'rede'; }).then(() => { emCurso = posse = null; return avisar(true); });
  }
  return emCurso;
}

async function apagar() {
  frescoAte = 0;
  pedido.clear();
  if (corte) corte.abort();
  await emCurso;
  erro = '';
  await Promise.all(Object.values(NOMES).map((n) => caches.delete(n)));
  await avisar(true);
}

self.addEventListener('message', (ev) => {
  const m = ev.data || {};
  if (m.jp27 === 'baixar') { ev.waitUntil(baixar(m.grupos || GRUPOS)); avisar(true); }
  else if (m.jp27 === 'apagar') ev.waitUntil(apagar());
  else if (m.jp27 === 'estado' && ev.source) ev.waitUntil(estado().then((e) => ev.source.postMessage(e)));
});

/* ---------- avisos no celular ---------- */
const AGENDA = 'app/avisos.json';
const DESTINO = 'app/destino.json';            // endereço interno, como a ANOTACAO

/* O serviço manda {web_push, notification}. O Safari 18.4 em diante também lê este formato e mostra
   o aviso por conta própria se o sw.js não responder. O navegador exige um aviso visível por envio. */
self.addEventListener('push', (ev) => {
  let n = {};
  try { n = ev.data.json().notification || {}; } catch (e) { /* sem conteúdo legível, sai o aviso genérico */ }
  ev.waitUntil(Promise.all([
    self.registration.showNotification(n.title || 'Japão 2027', {
      body: n.body || 'Abra o app para ver as datas de compra.',
      lang: 'pt-BR', tag: n.tag || 'jp27', renotify: true,
      icon: RAIZ + 'app/icones/icone-192.png', badge: RAIZ + 'app/icones/selo-96.png',
      data: { abrir: n.navigate }
    }),
    contar({ jp27: 'aviso', tag: n.tag })
  ]));
});

async function abrir(url) {
  if (/iPhone|iPad|iPod|Macintosh/.test(self.navigator.userAgent)) {
    // o app/app.js lê a anotação quando o iPhone abre a página inicial em vez desta
    await (await caches.open(NOMES.paginas)).put(RAIZ + DESTINO,
      new Response(JSON.stringify({ url, em: Date.now() }), { headers: { 'Content-Type': 'application/json' } }));
  }
  const janelas = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
  const aberta = janelas.find((j) => j.url.startsWith(RAIZ));
  if (aberta) {
    try {
      await aberta.focus();
      if (await aberta.navigate(url)) return;
    } catch (e) { /* janela que este sw.js não controla: abre outra */ }
  }
  await self.clients.openWindow(url);
}

self.addEventListener('notificationclick', (ev) => {
  ev.notification.close();
  const url = (ev.notification.data || {}).abrir || '';
  ev.waitUntil(abrir(url.startsWith(RAIZ) ? url : RAIZ + 'index.html'));
});

/* O navegador trocou o endereço de entrega: o serviço passa as escolhas do antigo para o novo. */
self.addEventListener('pushsubscriptionchange', (ev) => {
  const antiga = ev.oldSubscription;
  if (!antiga) return;                          // sem o antigo, o app/avisos.js acerta na próxima abertura
  ev.waitUntil((async () => {
    const { servico } = await (await guardado('paginas', AGENDA) || await fetch(RAIZ + AGENDA)).json();
    const nova = ev.newSubscription || await self.registration.pushManager.subscribe(antiga.options);
    const j = nova.toJSON();
    await fetch(servico + '/aparelho', {
      method: 'PUT', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ endpoint: j.endpoint, chaves: { p256dh: j.keys.p256dh, auth: j.keys.auth }, anterior: antiga.endpoint })
    });
  })());
});
