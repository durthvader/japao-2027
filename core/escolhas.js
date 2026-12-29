/* O mesmo conjunto de escolhas vale para o programa, o mapa geral e a lista dos dias.
   O gerador já calculou os percursos compatíveis. O navegador só escolhe entre eles. */
window.JP27Escolhas = function (catalogo, parque, dados, geo, fotos) {
  "use strict";
  const armazenamento = "jp27_escolhas_v1";
  const url = new URL(location.href);
  const chaveDia = n => String(n) + (parque && (n === 16 || n === 17) ? "u" : "");
  function ler() {
    try { return localStorage.getItem(armazenamento) || ""; } catch (_) { return ""; }
  }
  function gravar(valor) {
    try { localStorage.setItem(armazenamento, valor); } catch (_) { /* o link guarda o programa */ }
  }
  function decodificar(valor) {
    const obj = {};
    for (const bloco of valor.split(",")) {
      const [dia, ...ids] = bloco.split(".");
      if (/^(?:[1-9]|1[0-8]|1[67]u)$/.test(dia) && ids.every(id => /^[a-z0-9-]+$/.test(id))) obj[dia] = ids;
    }
    return obj;
  }
  function codificar(obj) {
    return Object.keys(obj).filter(k => obj[k].length).map(k => [k, ...obj[k]].join(".")).join(",");
  }
  const porLink = url.searchParams.has("opcoes");
  const salvas = decodificar(porLink ? url.searchParams.get("opcoes") : ler());
  const inicial = codificar(salvas);
  if (porLink) gravar(inicial);
  const porArquivo = location.protocol === "file:" || porLink || ler() !== inicial;
  if (porArquivo) {
    const propagar = a => {
      const href = a?.getAttribute("href") || "";
      if (!/^(?:dia-\d\d|index|ingressos|roteiro|logistica|preparacao|seul|guias|app|mapa)\.html(?:[?#]|$)/.test(href)) return;
      const u = new URL(href, location.href);
      u.searchParams.set("opcoes", inicial);
      a.setAttribute("href", href.split(/[?#]/)[0] + u.search + u.hash);
    };
    document.addEventListener("DOMContentLoaded", () => document.querySelectorAll("a[href]").forEach(propagar));
    document.addEventListener("click", ev => propagar(ev.target.closest("a")), true);
  } else {
    const conferir = () => { if (ler() !== inicial) location.reload(); };
    window.addEventListener("storage", ev => { if (!ev.key || ev.key === armazenamento) conferir(); });
    window.addEventListener("pageshow", ev => { if (ev.persisted) conferir(); });
  }

  function selecionar(k) {
    const c = catalogo[k];
    if (!c) return null;
    const ids = new Set(salvas[k] || []);
    if (k === "18" && !parque && salvas["17"]?.includes("museu")) {
      ids.delete("sem-malas");
      ids.add("aeroporto");
    }
    if (k === "2" && !parque && salvas["17"]?.includes("umeda")) ids.add("sem-mirante");
    const ativos = c.opcoes.filter(o => ids.has(o.id)).map(o => o.id);
    if (!Object.hasOwn(c.planos, ativos.join("."))) ativos.length = 0;
    return {c, ativos, plano: c.planos[ativos.join(".")], lista: indices => indices.map(i => c.banco[i])};
  }
  if (!geo) {
    // As duas bilheterias vendem sessões diferentes. Cada uma tem sua própria marca de compra.
    const kaminari = salvas["3"]?.includes("kaminari");
    const atual = kaminari ? "sumo" : "sumo-shinsekai";
    if (kaminari) {
      const guia = document.getElementById("sumo-escolha");
      if (guia) guia.innerHTML = 'O grupo vai ao Kaminari Ichimon às 16h. Para voltar ao Osaka Sumo Shinsekai às 18h, desativem a troca nas <a href="dia-03.html#alt-0">alternativas de 17/03</a>.';
      const modelo = document.querySelector('template[data-ing-troca="sumo-shinsekai"]');
      if (modelo) {
        const linha = document.getElementById(modelo.dataset.ingTroca);
        linha.closest(".ing-mes").querySelector("header p").textContent = modelo.dataset.mes;
        linha.replaceWith(modelo.content.cloneNode(true));
        document.querySelector("[data-ing-total]").textContent = modelo.dataset.total;
        document.querySelector("[data-ing-reais]").textContent = modelo.dataset.reais;
      }
      const prazo = document.querySelector('#listaPrazos [data-id="sumo-shinsekai"]');
      if (prazo) {
        prazo.dataset.id = atual;
        prazo.querySelector("a").href = "ingressos.html#" + atual;
        prazo.querySelector("strong").textContent = "Sumô no Kaminari Ichimon";
        prazo.querySelector(".prazo-nome small").textContent = "Osaka, 17/03 às 16h";
      }
      const aviso = document.querySelector('.day-compra [data-item="sumo-shinsekai"]');
      if (aviso) {
        aviso.dataset.item = atual;
        aviso.textContent = "sumô no Kaminari Ichimon";
      }
    }
    if (document.getElementById(atual)?.classList.contains("ing-item") &&
        ["#sumo", "#sumo-shinsekai", "#sumo-torneio"].includes(location.hash)) {
      history.replaceState(history.state, "", "#" + atual);
    }
    if (Array.isArray(dados.dias)) {
      for (const [i, dia] of dados.dias.entries()) {
        const e = selecionar(chaveDia(dia.n || (i + 1)));
        if (!e) continue;
        const {plano, lista} = e;
        if (!dia.n) {
          dia.titulo = plano.titulo;
          const titulo = document.querySelector('.etapa-dias time[datetime="'+dia.data+'"] + span');
          if (titulo) titulo.textContent = dia.titulo;
          continue;
        }
        Object.assign(dia, plano);
        for (const k of ["paradas", "pernas", "alternativas", "estacoes"]) dia[k] = lista(plano[k]);
      }
    } else {
      document.querySelectorAll(".day-card[data-data]").forEach(li => {
        const e = selecionar(chaveDia(Number(li.id.slice(3))));
        if (!e) return;
        const {plano, ativos} = e;
        li.querySelector("h3").textContent = plano.titulo;
        li.querySelector(".day-card-copy p").textContent = plano.visitas.join(" · ");
        const capa = li.querySelector(".day-foto img");
        if (ativos.length && capa && plano.capa && !plano.fotos.some(f => capa.src.endsWith("/"+f))) {
          capa.src = "fotos/" + plano.capa;
        }
        li.querySelector(".day-fatos").textContent = [plano.inicio+" às "+plano.fim, plano.pe && plano.pe+" a pé",
          ativos.length ? ativos.length + (ativos.length === 1 ? " escolha" : " escolhas") : ""].filter(Boolean).join(" · ");
      });
    }
    return;
  }

  const k = chaveDia(Number(location.pathname.match(/dia-(\d+)\.html/)[1]));
  const {c, ativos, plano, lista} = selecionar(k);
  const opcoes = c.opcoes;
  const porAlt = new Map();
  const ativadas = new Set(ativos);
  opcoes.forEach(o => (o.alt || []).forEach(i => porAlt.set(i, o)));
  const original = geo.paradas;
  const alternativas = geo.alternativas;
  Object.assign(geo, {titulo: plano.titulo, resumo: plano.resumo, passe: plano.passe, paradas: lista(plano.p),
    pernas: lista(plano.l), alternativas: lista(plano.op)});
  Object.assign(dados, {atividades: lista(plano.a), total: c.banco[plano.t], compras: c.banco[plano.c]});
  for (const [id, i] of Object.entries(plano.f)) fotos[id] = c.banco[i];
  document.title = geo.titulo;
  document.querySelector(".day-hero h1").textContent = geo.titulo;
  document.getElementById("day-map").setAttribute("aria-label", "Mapa de " + geo.titulo);

  function mudar(id) {
    const novos = {...salvas};
    let ids = [];
    if (id) {
      const possiveis = new Set(ativos);
      if (possiveis.has(id)) possiveis.delete(id);
      else {
        // Um clique na nova opção substitui apenas as incompatíveis.
        const ordem = opcoes.map(o => o.id);
        for (const outro of ativos) {
          const par = ordem.filter(i => i === id || i === outro).join(".");
          if (!Object.hasOwn(c.planos, par)) possiveis.delete(outro);
        }
        possiveis.add(id);
      }
      ids = opcoes.filter(o => possiveis.has(o.id)).map(o => o.id);
    }
    if (k === "2" && !parque && !ids.includes("sem-mirante") && novos["17"]) {
      novos["17"] = novos["17"].filter(x => x !== "umeda");
    }
    if ((k === "8" || k === "9") && ids.includes("asama")) {
      const outro = k === "8" ? "9" : "8";
      novos[outro] = (novos[outro] || []).filter(x => x !== "asama");
    }
    novos[k] = ids;
    if (k === "18" && !parque && !ids.includes("aeroporto") && novos["17"]) {
      novos["17"] = novos["17"].filter(x => x !== "museu");
    }
    const valor = codificar(novos);
    gravar(valor);
    if (porArquivo || ler() !== valor) url.searchParams.set("opcoes", valor);
    url.hash = "";
    const alvo = id ? document.querySelector('[data-escolha="'+id+'"]') : null;
    const foco = {id, topo: alvo?.getBoundingClientRect().top,
      mapa: document.getElementById("day-map-disclosure").open};
    // O recarregamento usa os dados embutidos e recria o mapa sem deixar pinos antigos.
    history.replaceState({...history.state, escolha: foco}, "", url.href);
    location.reload();
  }

  function botao(o) {
    const b = document.createElement("button");
    const ativo = ativadas.has(o.id);
    b.type = "button";
    b.className = "troca-dia";
    b.dataset.escolha = o.id;
    b.setAttribute("aria-pressed", String(ativo));
    b.textContent = ativo ? "✓ Desativar" : "+ Ativar";
    b.setAttribute("aria-label", (ativo ? "Desativar " : "Ativar ") + o.nome);
    b.addEventListener("click", () => mudar(o.id));
    return b;
  }
  function montar() {
    if (!opcoes.length) return;
    const painel = document.getElementById("day-alts-disclosure");
    const resumo = document.getElementById("altsTitulo");
    painel.hidden = false;
    resumo.textContent = "Alternativas (" + opcoes.length + ")" +
      (ativos.length ? " · " + ativos.length + (ativos.length === 1 ? " ativa" : " ativas") : "");
    const caixa = document.getElementById("escolhasDia");
    caixa.innerHTML = '<div class="escolhas-topo"><span>Escolham o que o grupo vai fazer. O programa e o mapa mudam juntos.</span>' +
      '<button type="button" class="link-simples" data-restaurar>Restaurar dia</button></div>';
    const limpar = caixa.querySelector("[data-restaurar]");
    limpar.hidden = !ativos.length;
    limpar.addEventListener("click", () => mudar(""));
    const lista = document.getElementById("alts");
    const programa = document.getElementById("route-heading");
    const irAoPrograma = () => {
      painel.open = false;
      programa.focus({preventScroll: true});
      programa.scrollIntoView({block: "start", behavior: "instant"});
    };
    // Duas opções podem usar o mesmo cartão de lugar.
    const modelos = new Map();
    for (const o of opcoes) {
      const indice = o.alt?.[0];
      let card = indice != null && lista.querySelector('article[data-alt="'+indice+'"]');
      if (card && modelos.has(indice)) {
        card = modelos.get(indice).cloneNode(true);
        card.removeAttribute("data-alt");
      } else if (card) modelos.set(indice, card.cloneNode(true));
      if (!card) {
        card = document.createElement("article");
        card.className = "alt";
        card.innerHTML = '<div class="alt-txt"><h3></h3><p class="alt-tipo"></p><p></p></div>';
        lista.appendChild(card);
      }
      for (const i of (o.alt || []).slice(1)) lista.querySelector('article[data-alt="'+i+'"]')?.remove();
      const ativo = ativadas.has(o.id);
      card.classList.toggle("escolhida", ativo);
      const corpo = card.querySelector(".alt-txt");
      corpo.querySelector("h3").textContent = o.nome;
      corpo.querySelector(".alt-tipo").textContent = ativo ? "No programa" : "Alternativa";
      corpo.querySelector(".alt-tipo + p").textContent = o.texto;
      const pe = corpo.querySelector(".alt-pe") || corpo.appendChild(document.createElement("div"));
      pe.className = "alt-pe";
      const destino = geo.alternativas[o.alt?.[0]]?.parada;
      const b = corpo.querySelector(".js-focus-alt");
      if (destino && b) {
        b.classList.replace("js-focus-alt", "js-focus-stop");
        b.dataset.id = destino;
      }
      pe.prepend(botao(o));
      if (ativo) {
        const ver = document.createElement("button");
        ver.type = "button";
        ver.className = "link-simples";
        ver.textContent = "Ver programa";
        ver.onclick = irAoPrograma;
        pe.appendChild(ver);
      }
      lista.appendChild(card);
    }
    const notas = [...lista.querySelectorAll("article[data-alt]")].filter(a => !porAlt.has(+a.dataset.alt));
    if (notas.length) {
      const h = document.createElement("h3");
      h.className = "orientacoes-titulo";
      h.textContent = "Orientações";
      notas.forEach(n => n.querySelector(".alt-tipo")?.remove());
      lista.append(h,...notas);
    }
    // Conserva o acesso ao cartão por links antigos e pelos pinos tracejados.
    const op = porAlt.get(+location.hash.match(/^#alt-(\d+)$/)?.[1]);
    if (op) painel.open = true;
    const foco = history.state?.escolha;
    if (foco) {
      history.replaceState({...history.state, escolha: null}, "", location.href);
      painel.open = true;
      document.getElementById("day-map-disclosure").open = !!foco.mapa;
      const alvo = document.querySelector('[data-escolha="'+foco.id+'"]') || resumo;
      requestAnimationFrame(() => {
        alvo.focus({preventScroll:true});
        window.scrollBy({top: alvo.getBoundingClientRect().top - (foco.topo || 95), behavior:"instant"});
      });
    }
    const acao = document.getElementById("acoesEscolhas");
    acao.hidden = false;
    const estado = acao.querySelector("[data-editar]");
    estado.textContent = ativos.length ? "Alterar escolhas ("+ativos.length+")" : "Escolher passeios";
    estado.onclick = () => {
      painel.open = true;
      resumo.focus({preventScroll:true});
      resumo.scrollIntoView({block:"start",behavior:"instant"});
    };
    const copiar = acao.querySelector("[data-copiar]");
    copiar.onclick = async () => {
      const link = new URL(location.href);
      link.hash = "";
      link.searchParams.set("osaka", parque ? "universal" : "padrao");
      link.searchParams.set("opcoes", inicial);
      try {
        await navigator.clipboard.writeText(link.href);
        copiar.textContent = "Link copiado";
        setTimeout(() => { copiar.textContent = "Copiar link do roteiro"; }, 2200);
      } catch (_) { window.prompt("Copie o link com as escolhas do grupo", link.href); }
    };
  }
  return {montar, original, alternativas};
};
