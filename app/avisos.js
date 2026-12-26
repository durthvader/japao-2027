/* ==========================================================================
   Japão 2027 — avisos no celular
   Liga, ajusta e desliga as notificações deste aparelho. A agenda vem do
   app/avisos.json, e quem envia é um serviço na Cloudflare. Ele guarda o endereço
   de entrega criado pelo navegador e as escolhas, e o sw.js mostra o que chega.

   Roda depois do app/app.js. O cartão fica em app.html; nas outras páginas, este
   arquivo só confere se o endereço de entrega mudou.
   ========================================================================== */
(function () {
  "use strict";

  const { RAIZ, ler, gravar, publicado, suporte, iphone, instalado } = window.JP27App;
  const el = (id) => document.getElementById(id);
  const TIPOS = ["contagem", "compras"];
  const DIA = 864e5;
  const aceita = suporte && "PushManager" in window && "Notification" in window;
  const android = /Android/.test(navigator.userAgent);

  let agenda = null;        // app/avisos.json
  let ligado = null;        // {contagem, compras, endereco, em}; null = desligado neste aparelho
  try { ligado = JSON.parse(ler("avisos") || "null") || null; } catch (e) { /* anotação ilegível: começa desligado */ }
  let ocupado = "", recado = "";

  /* jp27_avisos: vazio = a pessoa ainda não decidiu; 0 = desligou; senão, o que está ligado */
  function anotar(v) { ligado = v; gravar("avisos", v ? JSON.stringify(v) : "0"); }

  /* ---------- serviço ---------- */
  class Falha extends Error { constructor(motivo) { super(motivo); this.motivo = motivo; } }

  async function carregar() {
    if (agenda) return agenda;
    const r = await fetch(RAIZ + "app/avisos.json").catch(() => null);
    if (!r || !r.ok) throw new Falha("rede");
    return (agenda = await r.json());
  }

  async function pedir(metodo, caminho, corpo) {
    const corte = new AbortController(), prazo = setTimeout(() => corte.abort(), 15000);
    try {
      const r = await fetch(agenda.servico + caminho, {
        method: metodo, headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo), signal: corte.signal
      }).catch(() => { throw new Falha("rede"); });
      if (!r.ok) throw new Falha((await r.json().catch(() => ({}))).erro || "servico");
    } finally { clearTimeout(prazo); }
  }

  const binaria = (s) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), (c) => c.charCodeAt(0));

  /* O endereço de entrega deste navegador. Cria um se não houver. */
  async function assinar() {
    const sw = await Promise.race([navigator.serviceWorker.ready, new Promise((ok) => setTimeout(ok, 20000, null))]);
    if (!sw) throw new Falha("entrega");
    const chave = binaria(agenda.chave);
    let s = await sw.pushManager.getSubscription();
    const dela = s && s.options && s.options.applicationServerKey;
    if (dela && String(new Uint8Array(dela)) !== String(chave)) { await s.unsubscribe(); s = null; }
    try {
      return s || await sw.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: chave });
    } catch (e) { throw new Falha(e.name === "NotAllowedError" ? "permissao" : "entrega"); }
  }

  async function cadastrar(escolhas) {
    const j = (await assinar()).toJSON(), corpo = { endpoint: j.endpoint, chaves: { p256dh: j.keys.p256dh, auth: j.keys.auth } };
    TIPOS.forEach((t) => { corpo[t] = !!escolhas[t]; });
    if (ligado && ligado.endereco !== j.endpoint) corpo.anterior = ligado.endereco;
    await pedir("PUT", "/aparelho", corpo);
    anotar({ contagem: corpo.contagem, compras: corpo.compras, endereco: j.endpoint, em: Date.now() });
  }

  /* Uma vez por dia, ao abrir o app: o navegador pode ter trocado o endereço de entrega. */
  async function conferir() {
    if (!aceita || !ligado || Notification.permission !== "granted" || navigator.onLine === false) return;
    const sw = await navigator.serviceWorker.ready, s = await sw.pushManager.getSubscription();
    if (s && s.endpoint === ligado.endereco && Date.now() - ligado.em < DIA) return;
    try {
      await carregar();
      await cadastrar(ligado);
    } catch (e) {
      if (e.motivo !== "entrega" && e.motivo !== "permissao") return;      // sem rede, tenta na próxima vez
      ligado = null;
      gravar("avisos", "");                                                // a página inicial volta a oferecer
      recado = "Os avisos pararam neste aparelho. Ligue de novo.";
    }
    pintar();
  }

  /* ---------- textos ---------- */
  const RECADOS = {
    rede: "O serviço de avisos não respondeu. Confira a internet e tente de novo.",
    entrega: "Este navegador não criou o endereço de entrega dos avisos. Tente pelo Chrome ou pelo Safari.",
    permissao: "A permissão ficou sem resposta. Toque em “Ligar avisos” e escolha Permitir.",
    espere: "Espere alguns segundos e tente de novo.",
    cheio: "O serviço chegou ao limite de aparelhos e não aceitou este.",
    escolha: "Marque pelo menos um tipo de aviso."
  };

  const ONDE_LIBERAR = iphone ? "Abra Ajustes > Notificações > Japão 2027 e ative “Permitir Notificações”."
    : android && instalado ? "Segure o ícone do Fuji na tela inicial, toque em Informações do app e em Notificações, e permita."
      : "Toque no ícone à esquerda do endereço desta página, abra as permissões do site e permita as notificações.";
  // o aviso chegou ao navegador e não apareceu: quem segurou foi o sistema do aparelho
  const ONDE_ATIVAR = iphone || instalado && android ? ONDE_LIBERAR
    : android ? "Segure o ícone do navegador na tela inicial, toque em Informações do app e em Notificações, e permita."
      : "Abra as configurações do computador e ative as notificações do navegador.";

  const proximos = (n) => {
    if (!agenda) return [];
    const querer = ligado && TIPOS.some((t) => ligado[t]) ? ligado : marcadas();
    const todos = !TIPOS.some((t) => querer[t]);
    return agenda.avisos.filter((a) => Date.parse(a.quando) > Date.now() && (todos || querer[a.tipo])).slice(0, n);
  };

  /* O que dizer no cartão, conforme o aparelho e o ponto em que a pessoa está. */
  function situacao() {
    if (!publicado) return { titulo: "Cópia aberta do computador", texto: "Para receber avisos, abra durthvader.github.io/japao-2027 no celular." };
    if (iphone && !instalado) {
      return { titulo: "No iPhone, instale o app primeiro", texto: "Siga os passos de “Como instalar”, abra o ícone do Fuji e ligue os avisos por lá. O iPhone precisa do iOS 16.4 ou mais novo." };
    }
    if (!aceita) {
      return iphone ? { titulo: "Atualize o iPhone para receber avisos", texto: "Eles funcionam no iOS 16.4 ou mais novo. Veja em Ajustes > Geral > Atualização de Software." }
        : { titulo: "Este navegador não recebe avisos", texto: "Abra esta página no Chrome, fora da janela anônima." };
    }
    if (Notification.permission === "denied") return { titulo: "Avisos bloqueados neste aparelho", texto: ONDE_LIBERAR + " Depois, abra esta página de novo." };
    if (!ligado) return { titulo: "Avisos desligados", texto: "Toque em “Ligar avisos” e permita as notificações quando o celular perguntar.", escolher: true, botoes: ["avLigar"] };
    const a = proximos(1)[0], algum = TIPOS.some((t) => ligado[t]);
    return {
      titulo: algum ? "Avisos ligados neste aparelho" : "Nenhum aviso escolhido",
      texto: !algum ? RECADOS.escolha : a ? `O próximo chega ${a.rotulo}.` : agenda ? "A agenda não tem mais avisos." : "",
      escolher: true, botoes: ["avTestar", "avDesligar"]
    };
  }

  /* ---------- cartão ---------- */
  const marcadas = () => ({ contagem: !el("avContagem") || el("avContagem").checked, compras: !el("avCompras") || el("avCompras").checked });
  const por = (id, texto) => { const n = el(id); if (n.textContent !== texto) n.textContent = texto; };

  function pintar() {
    if (!el("avCartao")) return;
    const s = situacao();
    por("avTitulo", s.titulo);
    por("avTexto", s.texto);
    por("avRecado", ocupado || recado);
    el("avEscolha").hidden = !s.escolher;
    if (ligado && !ocupado) TIPOS.forEach((t) => { el(t === "contagem" ? "avContagem" : "avCompras").checked = !!ligado[t]; });
    document.querySelectorAll("#avCartao button, #avCartao input").forEach((b) => { b.disabled = !!ocupado; });
    document.querySelectorAll("#avCartao button").forEach((b) => { b.hidden = !(s.botoes || []).includes(b.id); });
    const lista = el("avLista"), linhas = proximos(4);
    el("avProximos").hidden = !linhas.length;
    lista.replaceChildren(...linhas.map((a) => {
      const li = document.createElement("li"), dia = document.createElement("span"), titulo = document.createElement("a");
      const hora = a.quando.slice(11, 16).replace(/^0/, "").replace(":", "h").replace(/h00$/, "h");
      dia.innerHTML = "<b></b><small></small>";
      dia.firstChild.textContent = a.quando.slice(8, 10) + "/" + a.quando.slice(5, 7);
      dia.lastChild.textContent = hora + (a.quando.endsWith("+09:00") ? " no Japão" : "");
      titulo.href = a.abrir;
      titulo.textContent = `“${a.titulo}”`;
      li.append(dia, titulo);
      return li;
    }));
  }

  /* Uma ação por vez: trava os botões, roda e traduz a falha. */
  async function fazer(texto, acao) {
    if (ocupado) return;
    ocupado = texto; recado = ""; pintar();
    try { await acao(); } catch (e) { recado = e.motivo in RECADOS ? RECADOS[e.motivo] : RECADOS.rede; }
    ocupado = ""; pintar();
  }

  const A_CAMINHO = "O serviço mandou um aviso de teste. Ele pode levar até um minuto para aparecer.";

  async function testar() {
    try {
      await pedir("POST", "/aparelho/teste", { endpoint: ligado.endereco });
    } catch (e) {
      if (e.motivo === "expirou" || e.motivo === "desconhecido") {
        // o serviço não tem mais este endereço: cria outro e tenta uma vez
        const s = await (await navigator.serviceWorker.ready).pushManager.getSubscription();
        if (s && e.motivo === "expirou") await s.unsubscribe();
        await cadastrar(ligado);
        await pedir("POST", "/aparelho/teste", { endpoint: ligado.endereco });
      } else throw e;
    }
    recado = A_CAMINHO;
  }

  function ligarPagina() {
    if (!el("avCartao")) return;
    el("avLigar").addEventListener("click", () => {
      if (!TIPOS.some((t) => marcadas()[t])) { recado = RECADOS.escolha; pintar(); return; }
      const escolhas = marcadas();
      fazer("Esperando a sua permissão…", async () => {
        // o pedido de permissão precisa sair direto do toque, antes de qualquer espera
        const resposta = await Notification.requestPermission();
        if (resposta === "denied") return;                   // o cartão explica como liberar
        if (resposta !== "granted") throw new Falha("permissao");
        por("avRecado", ocupado = "Ligando os avisos…");
        await carregar();
        await cadastrar(escolhas);
        await testar();
      });
    });
    el("avTestar").addEventListener("click", () => fazer("Mandando o teste…", async () => { await carregar(); await testar(); }));
    el("avDesligar").addEventListener("click", () => fazer("Desligando…", async () => {
      const s = await (await navigator.serviceWorker.ready).pushManager.getSubscription(), endereco = ligado.endereco;
      if (s) await s.unsubscribe();
      anotar(null);
      recado = "Avisos desligados.";
      // sem o endereço, nada mais chega; se o serviço não responder agora, ele apaga o registro no próximo envio
      await carregar().then(() => pedir("DELETE", "/aparelho", { endpoint: endereco })).catch(() => {});
    }));
    ["avContagem", "avCompras"].forEach((id) => el(id).addEventListener("change", () => {
      if (!ligado) { recado = ""; pintar(); return; }
      const escolhas = marcadas();
      fazer("Guardando a escolha…", async () => { await carregar(); await cadastrar(escolhas); recado = "Escolha guardada."; });
    }));
    if (suporte) {
      navigator.serviceWorker.addEventListener("message", (ev) => {
        if (!ev.data || ev.data.jp27 !== "aviso" || ev.data.tag !== "teste") return;
        recado = "O aviso de teste chegou. Se você não viu a notificação, ela está desligada no aparelho. " + ONDE_ATIVAR;
        pintar();
      });
    }
    document.addEventListener("visibilitychange", () => { if (!document.hidden) pintar(); });
    if (publicado) carregar().then(pintar, () => {});
  }

  /* ---------- convite na página inicial do app ---------- */
  function ligarConvite() {
    const cartao = el("avConvite");
    if (!cartao) return;
    cartao.querySelector(".app-x").addEventListener("click", () => {
      gravar("avisos_convite", "0");
      document.documentElement.classList.remove("convite-avisos");
    });
  }

  ligarPagina();
  ligarConvite();
  pintar();
  if (document.readyState === "complete") conferir(); else addEventListener("load", conferir, { once: true });
})();
