/* ==========================================================================
   Japão 2027 — app
   Registra o sw.js, decide o que guardar no aparelho, mostra o andamento e cuida
   da instalação. Todas as páginas carregam este arquivo.

   Quem instala o app (ou toca em "Guardar neste navegador") recebe páginas, fotos
   e mapas. Quem só visita o site guarda as páginas. O download corre no sw.js e
   continua quando a pessoa troca de página.
   ========================================================================== */
(function () {
  "use strict";

  const RAIZ = new URL("../", document.currentScript.src).href;
  const TUDO = ["paginas", "fotos", "mapas"];
  const MINUTO = 60000;
  const el = (id) => document.getElementById(id);
  const ler = (k) => { try { return localStorage.getItem("jp27_" + k); } catch (e) { return null; } };
  const gravar = (k, v) => { try { localStorage.setItem("jp27_" + k, v); } catch (e) { /* janela anônima */ } };

  const publicado = window.isSecureContext && /^https?:$/.test(location.protocol);
  const suporte = publicado && "serviceWorker" in navigator && "caches" in window;
  const iphone = /iPhone|iPad|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const instalado = navigator.standalone === true || ["standalone", "minimal-ui", "fullscreen"].some((m) => matchMedia(`(display-mode: ${m})`).matches);

  window.JP27App = { RAIZ, ler, gravar, publicado, suporte, iphone, instalado };   // para o app/avisos.js

  let estado = null;       // último retrato mandado pelo sw.js
  let registro = null;
  let convite = null;      // pedido de instalação guardado pelo Chrome e pelo Edge
  let ultimoPedido = 0;
  let anunciar = ler("completo") !== "1";   // falta dizer que o primeiro download terminou

  /* ---------- o que guardar ---------- */
  function grupos() {
    const escolha = ler("offline");
    if (escolha === "0") return [];
    return instalado || escolha === "1" ? TUDO : ["paginas"];
  }
  const querTudo = () => grupos().length === TUDO.length;
  const esperaWifi = () => querTudo() && (navigator.connection || {}).type === "cellular" && ler("moveis") !== "1";
  const pedidos = () => grupos().filter((g) => g !== "mapas" || !esperaWifi());
  const temDados = () => !!estado && estado.grupos.length > 0;
  const falta = (quais) => !temDados() || estado.grupos.some((g) => quais.includes(g.id) && !g.pronto);

  function dizer(msg) { if (registro && registro.active) registro.active.postMessage(msg); }

  function baixar() {
    const quais = pedidos();
    if (!quais.length || navigator.onLine === false) return;
    ultimoPedido = Date.now();
    gravar("conferido", ultimoPedido);
    dizer({ jp27: "baixar", grupos: quais });
    // pede uma vez para o navegador não apagar os arquivos quando faltar espaço
    if (querTudo() && ler("fixo") !== "1" && navigator.storage && navigator.storage.persist) {
      gravar("fixo", "1");
      navigator.storage.persist().catch(() => {});
    }
  }

  /* Tempo até tentar de novo, conforme o que parou o download. */
  const PAUSA = { "": 4000, rede: 20000, versao: 3 * MINUTO, espaco: Infinity };

  function receber(novo) {
    estado = novo;
    if (temDados() && !falta(TUDO)) gravar("completo", "1");
    else if (!novo.jaCompleto) gravar("completo", "0");
    const incompleto = falta(pedidos());
    if (incompleto && !novo.baixando && !document.hidden && Date.now() - ultimoPedido > PAUSA[novo.erro || ""]) baixar();
    pintar();
  }

  function comecar() {
    const sw = navigator.serviceWorker;
    sw.addEventListener("message", (ev) => { if (ev.data && ev.data.jp27 === "estado") receber(ev.data); });
    if (sw.startMessages) sw.startMessages();
    sw.register(RAIZ + "sw.js", { scope: RAIZ }).then(() => sw.ready).then((r) => {
      registro = r;
      const visitante = !querTudo();
      if (visitante && (navigator.connection || {}).saveData) { dizer({ jp27: "estado" }); return; }
      // confere se há páginas novas; quem já conferiu há menos de 10 min só pede o retrato
      if (Date.now() - Number(ler("conferido") || 0) > 10 * MINUTO) baixar();
      dizer({ jp27: "estado" });
      // o navegador encerra o service worker parado; a pergunta o acorda, e receber() retoma o que faltar
      setInterval(() => {
        const quais = pedidos();
        if (quais.length && falta(quais) && !document.hidden && navigator.onLine !== false && (estado || {}).erro !== "espaco") dizer({ jp27: "estado" });
      }, 5000);
    }).catch(() => { pintar(); });
    addEventListener("online", () => { ultimoPedido = 0; dizer({ jp27: "estado" }); });
    addEventListener("offline", pintar);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) dizer({ jp27: "estado" }); });
  }

  /* ---------- instalação ---------- */
  addEventListener("beforeinstallprompt", (ev) => { ev.preventDefault(); convite = ev; pintar(); });
  addEventListener("appinstalled", () => { convite = null; guardarTudo(); });

  function guardarTudo() {
    gravar("offline", "1");
    ultimoPedido = 0;
    baixar();
    dizer({ jp27: "estado" });
    pintar();
  }

  /* ---------- textos ---------- */
  const mb = (n) => (n < 5e4 ? "0" : n >= 9.95e6 ? String(Math.round(n / 1e6)) : (n / 1e6).toFixed(1).replace(".", ","));

  function quando(iso) {
    if (!iso) return "";
    const d = new Date(iso), hoje = new Date();
    const hora = d.getHours() + "h" + (d.getMinutes() ? String(d.getMinutes()).padStart(2, "0") : "");
    if (d.toDateString() === hoje.toDateString()) return "hoje às " + hora;
    return `em ${String(d.getDate()).padStart(2, "0")}/${String(d.getMonth() + 1).padStart(2, "0")} às ${hora}`;
  }

  /* O que dizer na página do app e no aviso flutuante, conforme o ponto em que o download está. */
  function situacao() {
    if (!publicado) {
      return { id: "arquivo", titulo: "Cópia aberta do computador", texto: "Para instalar, abra durthvader.github.io/japao-2027 no celular.", botoes: [] };
    }
    if (!suporte) {
      return { id: "sem", titulo: "Este navegador não guarda o site", texto: "Abra esta página no Safari do iPhone ou no Chrome, fora da janela anônima.", botoes: [] };
    }
    if (!querTudo()) {
      return {
        id: "convite", titulo: instalado ? "Nada guardado neste aparelho" : "Instale para usar sem internet",
        parte: temDados() ? mb(estado.total) + " MB" : null,   // sem a lista, fica o tamanho que já está na página
        texto: instalado ? "Baixe tudo de novo para abrir o roteiro e os mapas sem internet."
          : "Depois de instalar, abra o ícone uma vez no Wi‑Fi e espere aparecer “Tudo guardado”.",
        botoes: [convite ? "appInstalar" : "", instalado || !iphone ? "appGuardar" : ""]
      };
    }
    const tudoPronto = "O roteiro e os mapas abrem sem internet.";
    if (!temDados() && ler("completo") === "1") {   // o sw.js ainda não respondeu; vale o que ele disse da última vez
      return { id: "pronto", titulo: "Tudo guardado", parte: null, fracao: 1, texto: tudoPronto, botoes: ["appConferir", "appApagar"] };
    }
    if (!temDados()) {
      return navigator.onLine === false
        ? { id: "parado", titulo: "Sem internet", texto: "O download começa quando a conexão voltar.", botoes: [] }
        : { id: "baixando", titulo: "Preparando o download", texto: "Deixe o app aberto até aparecer “Tudo guardado”.", botoes: [] };
    }
    const fracao = estado.total ? estado.feito / estado.total : 0, parte = `${mb(estado.feito)} de ${mb(estado.total)} MB`;
    if (!falta(TUDO)) {
      return {
        id: "pronto", titulo: "Tudo guardado", parte: mb(estado.total) + " MB", fracao: 1,
        texto: estado.baixando ? "Procurando páginas e mapas novos…"
          : tudoPronto + (estado.quando ? ` Última conferência ${quando(estado.quando)}.` : ""),
        botoes: ["appConferir", "appApagar"]
      };
    }
    if (estado.erro === "espaco" && !estado.baixando) {
      return { id: "erro", titulo: "Falta espaço no aparelho", parte, fracao, texto: "Libere pelo menos 100 MB e tente de novo.", botoes: ["appTentar", "appApagar"] };
    }
    if (navigator.onLine === false) {
      return { id: "parado", titulo: "Download parado", parte, fracao, texto: "Sem internet agora. O download continua de onde parou quando a conexão voltar.", botoes: ["appApagar"] };
    }
    if (esperaWifi() && !falta(pedidos())) {
      return { id: "wifi", titulo: "Faltam os mapas", parte, fracao, texto: "O celular está nos dados móveis. Os mapas baixam no próximo Wi‑Fi, ou agora, se você preferir.", botoes: ["appMoveis", "appApagar"] };
    }
    if (estado.erro === "versao" && !estado.baixando) {
      return { id: "erro", titulo: "O site está sendo atualizado", parte, fracao, texto: "Os arquivos novos ainda estão chegando ao servidor. O download recomeça em alguns minutos.", botoes: ["appTentar", "appApagar"] };
    }
    if (estado.erro === "rede" && !estado.baixando) {
      return { id: "erro", titulo: "Download parado", parte, fracao, texto: "A conexão falhou. O download continua de onde parou.", botoes: ["appTentar", "appApagar"] };
    }
    return {
      id: "baixando", titulo: estado.jaCompleto ? "Baixando a atualização" : "Guardando no aparelho", parte, fracao,
      texto: "Deixe o app aberto até aparecer “Tudo guardado”.", botoes: ["appApagar"]
    };
  }

  /* ---------- página do app ---------- */
  const por = (id, texto) => { const n = el(id); if (n && n.textContent !== texto) n.textContent = texto; };

  function pintarPagina(s) {
    if (!el("appCartao")) return;
    por("appTitulo", s.titulo);
    if (s.parte !== null) por("appParte", s.parte || "");
    por("appTexto", s.texto);
    const barra = el("appBarra");
    barra.hidden = s.fracao === undefined;
    barra.setAttribute("aria-valuenow", Math.round((s.fracao || 0) * 100));
    barra.firstElementChild.style.width = (s.fracao || 0) * 100 + "%";
    document.querySelectorAll("#appCartao button").forEach((b) => { b.hidden = !s.botoes.includes(b.id); });
    por("appGuardar", instalado ? "Baixar tudo" : "Guardar neste navegador");
    document.querySelectorAll("[data-app-parte]").forEach((li) => {
      const id = li.getAttribute("data-app-parte");
      const g = temDados() && (estado.grupos.find((x) => x.id === id) || (estado.grupos.find((x) => x.id === "mapas").partes || []).find((p) => p.arq === id));
      const onde = li.querySelector(".app-estado");
      const pronto = !!g && g.pronto, andando = !!g && !g.pronto && g.feito > 0 && estado.baixando;
      li.classList.toggle("is-ok", pronto);
      const texto = pronto ? "Guardado" : andando ? Math.floor(g.feito / g.bytes * 100) + "%" : "";
      if (onde.textContent !== texto) onde.textContent = texto;
    });
  }

  function ligarPagina() {
    if (!el("appCartao")) return;
    const ao = (id, fn) => el(id).addEventListener("click", fn);
    ao("appInstalar", () => {
      const c = convite;
      if (!c) return;
      c.prompt();
      c.userChoice.then((r) => { if (r.outcome === "accepted") convite = null; pintar(); });
    });
    ao("appGuardar", guardarTudo);
    ao("appTentar", guardarTudo);
    ao("appMoveis", () => { gravar("moveis", "1"); guardarTudo(); });
    ao("appConferir", () => {
      if (navigator.onLine === false) { por("appTexto", "Sem internet agora. O roteiro guardado continua abrindo."); return; }
      por("appTexto", "Procurando páginas e mapas novos…");
      baixar();
    });
    ao("appApagar", () => {
      if (!confirm("Apagar deste aparelho as páginas, as fotos e os mapas guardados? As marcações do checklist continuam.")) return;
      gravar("offline", "0");
      gravar("completo", "0");
      dizer({ jp27: "apagar" });
    });
  }

  /* ---------- aviso flutuante: o andamento do primeiro download, nas outras páginas ---------- */
  let aviso = null, avisoTexto = "";

  function pintarAviso(s) {
    let fechado = false;
    try { fechado = sessionStorage.getItem("jp27_aviso") === "0"; } catch (e) { /* janela anônima */ }
    // uma atualização, depois do primeiro download completo, corre sem aviso
    const incompleto = suporte && querTudo() && temDados() && s.id !== "pronto" && !estado.jaCompleto;
    if (incompleto) anunciar = true;
    const mostrar = !el("appCartao") && !fechado && (incompleto || (s.id === "pronto" && anunciar));
    if (!mostrar) {
      if (aviso) { aviso.remove(); aviso = null; avisoTexto = ""; }
      return;
    }
    if (!aviso) {
      aviso = document.createElement("section");
      aviso.className = "app-aviso";
      aviso.setAttribute("aria-label", "Download do app");
      aviso.innerHTML = '<p><strong></strong> <span></span></p><div class="progress-track"><i></i></div><p class="app-aviso-texto" role="status"></p>' +
        '<div class="app-aviso-acoes"><button type="button" class="plink" data-moveis hidden>Baixar agora</button><a class="link-simples" href="app.html">Ver detalhes</a></div>' +
        '<button type="button" class="app-x" aria-label="Fechar aviso"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg></button>';
      aviso.querySelector(".app-x").addEventListener("click", () => {
        try { sessionStorage.setItem("jp27_aviso", "0"); } catch (e) { /* janela anônima */ }
        pintar();
      });
      aviso.querySelector("[data-moveis]").addEventListener("click", () => { gravar("moveis", "1"); guardarTudo(); });
      document.body.appendChild(aviso);
    }
    aviso.querySelector("strong").textContent = s.titulo;
    aviso.querySelector("span").textContent = s.parte || "";
    aviso.querySelector("i").style.width = (s.fracao || 0) * 100 + "%";
    aviso.querySelector("[data-moveis]").hidden = s.id !== "wifi";
    if (s.texto !== avisoTexto) { avisoTexto = s.texto; aviso.querySelector(".app-aviso-texto").textContent = s.texto; }
  }

  function pintar() {
    const s = situacao();
    pintarPagina(s);
    pintarAviso(s);
  }

  /* ---------- calendário no iPhone ---------- */
  /* O iPhone assina o endereço do ingressos.ics e atualiza as datas quando elas mudam no site.
     https://support.apple.com/pt-br/guide/iphone/iph3d1110d4/ios */
  function ligarCalendario() {
    if (!publicado || !iphone) return;
    document.documentElement.classList.add("iphone");
    document.querySelectorAll('a[href$=".ics"]').forEach((a) => {
      a.href = a.href.replace(/^https?:/, "webcal:");
      a.removeAttribute("download");
    });
  }

  /* ---------- aviso tocado no iPhone ---------- */
  /* Com o app fechado, alguns iPhones abrem a página inicial em vez da página do aviso. O sw.js deixa
     anotado para onde ir. https://bugs.webkit.org/show_bug.cgi?id=263687 */
  async function seguirAviso() {
    if (!suporte || !iphone || document.hidden) return;
    const c = await caches.open("jp27-paginas"), r = await c.match(RAIZ + "app/destino.json");
    if (!r) return;
    const { url, em } = await r.json();
    await c.delete(RAIZ + "app/destino.json");
    if (Date.now() - em < 20000 && url !== location.href) location.replace(url);
  }

  /* ---------- convite na página inicial ---------- */
  function ligarConvite() {
    const cartao = el("appConvite");
    if (!cartao) return;
    cartao.querySelector(".app-x").addEventListener("click", () => {
      gravar("convite", "0");
      document.documentElement.classList.add("sem-convite");
    });
  }

  if (instalado) document.documentElement.classList.add("dentro-do-app");
  ligarPagina();
  ligarCalendario();
  ligarConvite();
  // o iPhone às vezes abre o app antes de o sw.js terminar a anotação: olha duas vezes
  [0, 1500].forEach((ms) => setTimeout(() => seguirAviso().catch(() => {}), ms));
  // com o app já aberto, espera o sw.js navegar por conta própria
  document.addEventListener("visibilitychange", () => setTimeout(() => seguirAviso().catch(() => {}), 600));
  pintar();
  if (suporte) {
    // a página termina de abrir antes de o download começar
    const depois = () => setTimeout(comecar, querTudo() ? 300 : 3000);
    if (document.readyState === "complete") depois(); else addEventListener("load", depois, { once: true });
  }
})();
