/* ==========================================================================
   Japão 2027 — base dos mapas
   Desenha no Leaflet os recortes do OpenStreetMap que o mapas.py grava em
   app/mapas/. Cada arquivo é lido do aparelho, quando já foi baixado pelo app,
   ou em pedaços pela internet. As páginas carregam este arquivo só quando um
   mapa é aberto (JP27Shared.carregarMapa).
   ========================================================================== */
(function (root) {
  "use strict";

  const L = root.L, PL = root.protomapsL;
  const PASTA = new URL("mapas/", document.currentScript.src).href;
  const GUARDADOS = "jp27-mapas";
  const CREDITO = '<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">© OpenStreetMap</a>';
  const LIMITES = [[22, 118], [50, 154]];
  const SANS = '"Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Arial, sans-serif';
  const JAPONES = '"Hiragino Sans", "Yu Gothic UI", "Yu Gothic", "Noto Sans JP", Meiryo, sans-serif';

  /* ---------- cores: as do site, em tema claro e escuro ---------- */
  const CLARO = {
    agua: "#c5d8dc", terra: "#f4f2ea", mata: "#dfe7d5", parque: "#d3e1c4", areia: "#eee3c6",
    aeroporto: "#e6e4da", calcada: "#ebe4d4", plataforma: "#d5d2c6", predio: "#e4dfd2", predioBorda: "#d3cdbd",
    via: "#ffffff", viaBorda: "#d5d1c3", avenida: "#fffdf6", avenidaBorda: "#c9c3b0", expressa: "#ecd9b0", expressaBorda: "#cdb384",
    calcadao: "#f2e2c8", trilha: "#b9a98a", trem: "#7f8a83", tremClaro: "#f4f2ea", metro: "#9fb0a8", limite: "#a9b0a6",
    texto: "#253b36", fraco: "#58685f", rua: "#6b7469", mar: "#5a7f88", verde: "#47632c", estacao: "#204e46", halo: "#f8f6ef",
    servico: "#7a5a1f"
  };
  const ESCURO = {
    agua: "#10262e", terra: "#1d2f29", mata: "#213a2f", parque: "#26442f", areia: "#3a3a2b",
    aeroporto: "#263730", calcada: "#2a3c34", plataforma: "#33473e", predio: "#283c35", predioBorda: "#344a41",
    via: "#3b5248", viaBorda: "#1a2a25", avenida: "#4a6358", avenidaBorda: "#192823", expressa: "#6a6042", expressaBorda: "#1c2a24",
    calcadao: "#4d5442", trilha: "#6f7a62", trem: "#84968c", tremClaro: "#1d2f29", metro: "#5f766b", limite: "#61756a",
    texto: "#edf0e6", fraco: "#b4c2b7", rua: "#a3b2a7", mar: "#86aab3", verde: "#a7c973", estacao: "#bcdbc4", halo: "#172622",
    servico: "#e0bd7c"
  };

  /* ---------- leitura dos arquivos ---------- */
  function lista() { return (root.JP27_MAPAS && root.JP27_MAPAS.mapas) || []; }

  async function guardado(nome) {
    try {
      if (!root.caches || !(await caches.has(GUARDADOS))) return null;
      const r = await (await caches.open(GUARDADOS)).match(PASTA + nome);
      return r ? await r.blob() : null;
    } catch (e) { return null; }
  }

  /* A rede do celular falha por instantes: tenta mais duas vezes antes de deixar um pedaço em branco. */
  async function baixar(endereco, opcoes) {
    for (let vez = 1; ; vez++) {
      try {
        return await fetch(endereco, opcoes);
      } catch (e) {
        if (vez === 3 || navigator.onLine === false || !(e instanceof TypeError)) throw e;
        await new Promise((seguir) => setTimeout(seguir, 250 * vez));
      }
    }
  }

  /* No Windows, o Chrome e o Edge às vezes devolvem bytes trocados dos pedaços que guardaram,
     e o bloco fica em branco. Neles, cada pedaço vem sempre da rede. */
  const SEM_CACHE = /Windows/.test(navigator.userAgent) && /Chrome|Chromium|Edg|OPR|Brave/.test(navigator.userAgent);

  /* Fonte de bytes para o PMTiles: o arquivo guardado, ou pedaços pela internet. */
  function fonte(m) {
    let blob = null;
    const preparo = guardado(m.arquivo).then((b) => { blob = b; });
    return {
      getKey: () => m.arquivo,
      getBytes: async (inicio, tamanho, sinal) => {
        await preparo;
        if (!blob) {
          const r = await baixar(PASTA + m.arquivo + "?v=" + (m.versao || ""), {
            signal: sinal, cache: SEM_CACHE ? "no-store" : "default", headers: { Range: `bytes=${inicio}-${inicio + tamanho - 1}` }
          });
          if (r.status === 206) return { data: await r.arrayBuffer() };
          if (!r.ok) throw new Error("mapa " + m.arquivo + ": " + r.status);
          blob = await r.blob();   // servidor sem leitura por partes: fica com o arquivo inteiro
        }
        return { data: await blob.slice(inicio, inicio + tamanho).arrayBuffer() };
      }
    };
  }

  const abertos = {};
  function arquivo(m) {
    return abertos[m.id] || (abertos[m.id] = new root.pmtiles.PMTiles(fonte(m)));
  }

  /* Um arquivo só é consultado se o bloco cair dentro da área dele. */
  function cobre(m, z, x, y) {
    if (z < m.de || z > m.ate) return false;
    const n = 2 ** z, lat = (v) => Math.atan(Math.sinh(Math.PI * (1 - 2 * v / n))) * 180 / Math.PI;
    const [oeste, sul, leste, norte] = m.area;
    return x / n * 360 - 180 < leste && (x + 1) / n * 360 - 180 > oeste && lat(y) > sul && lat(y + 1) < norte;
  }

  async function achar(z, x, y, sinal) {
    for (const m of lista()) {
      if (!cobre(m, z, x, y)) continue;
      try {
        const r = await arquivo(m).getZxy(z, x, y, sinal);
        if (r) return r;
      } catch (e) {
        if (!e || e.name !== "AbortError") delete abertos[m.id];   // a biblioteca guarda a falha; o próximo pedido recomeça
        throw e;
      }
    }
    return null;
  }

  /* Onde o recorte não chega, amplia o bloco do nível anterior em vez de deixar um buraco. */
  async function bloco(c, lado) {
    for (let d = 0; c.z - d >= 4; d++) {
      const pai = { z: c.z - d, x: c.x >> d, y: c.y >> d };
      const dados = await achar(pai.z, pai.x, pai.y);
      if (!dados) continue;
      const camadas = await new PL.PmtilesSource({ getZxy: async () => dados }, false).get(pai, lado * 2 ** d);
      if (!d) return camadas;
      const ox = (c.x - (pai.x << d)) * lado, oy = (c.y - (pai.y << d)) * lado, sobra = 40;
      const saida = new Map();
      camadas.forEach((feicoes, nome) => {
        saida.set(nome, feicoes.filter((f) =>
          f.bbox.maxX > ox - sobra && f.bbox.minX < ox + lado + sobra && f.bbox.maxY > oy - sobra && f.bbox.minY < oy + lado + sobra
        ).map((f) => {
          for (const parte of f.geom) for (const p of parte) { p.x -= ox; p.y -= oy; }
          f.bbox.minX -= ox; f.bbox.maxX -= ox; f.bbox.minY -= oy; f.bbox.maxY -= oy;
          return f;
        }));
      });
      return saida;
    }
    return new Map();
  }

  /* ---------- desenho ---------- */
  const escala = (pontos) => PL.exp(1.5, pontos);
  const tipo = (...t) => (z, f) => t.indexOf(f.props.t) >= 0;

  const LARGURA = {
    expressa: escala([[5, .5], [8, 1.1], [10, 1.6], [12, 2.4], [14, 3.8], [16, 8], [18, 18]]),
    avenida: escala([[8, .4], [10, .9], [12, 1.7], [14, 3.4], [16, 8.5], [18, 22]]),
    coletora: escala([[11, .5], [13, 1.4], [14, 2.4], [16, 6.5], [18, 18]]),
    rua: escala([[13, .5], [14, 1.1], [15, 2.2], [16, 4.6], [18, 14]]),
    calcadao: escala([[13, .5], [14, 1.2], [16, 4.2], [18, 12]]),
    servico: escala([[15, .4], [16, 1.6], [18, 6]]),
    trilha: escala([[14, .5], [16, 1.1], [18, 2.4]])
  };

  function regrasDePintura(c) {
    const area = (camada, cor, filtro, extra) => Object.assign({
      dataLayer: camada, filter: filtro, symbolizer: new PL.PolygonSymbolizer({ fill: cor })
    }, extra);
    const linha = (camada, filtro, cor, largura, extra, opcoes) => Object.assign({
      dataLayer: camada, filter: filtro,
      symbolizer: new PL.LineSymbolizer(Object.assign({ color: cor, width: largura, lineCap: "round", lineJoin: "round" }, opcoes))
    }, extra);
    const borda = (t, cor, minimo) => linha("vias", (z, f) => f.props.t === t && !f.props.s, cor,
      (z) => LARGURA[t](z) + (z >= 16 ? 1.8 : 1.2), { minzoom: minimo });
    const via = (t, cor, minimo) => linha("vias", (z, f) => f.props.t === t && !f.props.s, cor, LARGURA[t], { minzoom: minimo });
    const tracejado = (camada, filtro, cor, largura, traco, extra) => ({
      dataLayer: camada, filter: filtro, ...extra,
      symbolizer: new PL.LineSymbolizer({ color: cor, width: largura, dash: traco, dashColor: cor, dashWidth: largura, perFeature: true })
    });

    return [
      area("terra", c.terra),
      area("verde", c.mata, tipo("mata")),
      area("verde", c.parque, tipo("parque")),
      area("piso", c.aeroporto, tipo("aeroporto")),
      area("piso", c.areia, tipo("areia")),
      { dataLayer: "agua", filter: (z, f) => f.geomType === 3, symbolizer: new PL.PolygonSymbolizer({ fill: c.agua }) },
      linha("agua", (z, f) => f.geomType === 2 && f.props.t === "rio", c.agua, escala([[11, .5], [14, 1.4], [18, 7]])),
      linha("agua", (z, f) => f.geomType === 2 && f.props.t === "corrego", c.agua, escala([[14, .6], [18, 3]])),
      area("piso", c.calcada, tipo("calcada")),
      area("piso", c.plataforma, tipo("plataforma")),
      { dataLayer: "predios", minzoom: 16, symbolizer: new PL.PolygonSymbolizer({ fill: c.predio, stroke: c.predioBorda, width: (z) => (z >= 17 ? .7 : 0) }) },

      tracejado("vias", tipo("trilha"), c.trilha, LARGURA.trilha, [3, 2], { minzoom: 15 }),
      borda("servico", c.viaBorda, 16),
      borda("calcadao", c.viaBorda, 15),
      borda("rua", c.viaBorda, 14),
      borda("coletora", c.viaBorda, 13),
      borda("avenida", c.avenidaBorda, 11),
      via("servico", c.via, 16),
      via("calcadao", c.calcadao, 14),
      tracejado("vias", tipo("escada"), c.trilha, escala([[14, 1.4], [16, 3], [18, 7]]), [1.4, 1.4], { minzoom: 15 }),
      via("rua", c.via, 14),
      via("coletora", c.via, 12),
      via("avenida", c.avenida, 9),
      linha("trilhos", (z, f) => f.props.t === "patio", c.trem, escala([[15, .5], [18, 1.6]]), { minzoom: 16 }),
      tracejado("trilhos", (z, f) => f.props.t !== "patio" && f.props.s, c.metro, escala([[11, .8], [14, 1.6], [18, 3.4]]), [5, 4], { minzoom: 12 }),
      linha("trilhos", (z, f) => f.props.t !== "patio" && !f.props.s, c.trem, escala([[10, .7], [13, 1.5], [16, 3], [18, 4.6]]), {}, { lineCap: "butt" }),
      tracejado("trilhos", (z, f) => f.props.t !== "patio" && !f.props.s, c.tremClaro, escala([[13, .7], [16, 1.6], [18, 2.8]]), [7, 7], { minzoom: 14 }),
      borda("expressa", c.expressaBorda, 8),
      via("expressa", c.expressa, 5),
      tracejado("vias", tipo("balsa"), c.mar, () => 1, [4, 5], { minzoom: 10 }),
      linha("limites", tipo("pais"), c.limite, () => 1.4)
    ];
  }

  /* ---------- rótulos ---------- */
  function quebrar(texto, limite) {
    if (texto.length <= limite || texto.indexOf(" ") < 0) return [texto];
    const partes = texto.split(" "), linhas = [""];
    const alvo = Math.max(limite, Math.ceil(texto.length / 2));
    partes.forEach((p) => {
      const i = linhas.length - 1;
      if (linhas[i] && linhas[i].length + 1 + p.length > alvo) linhas.push(p);
      else linhas[i] += (linhas[i] ? " " : "") + p;
    });
    return linhas;
  }

  const val = (v, z, f) => (typeof v === "function" ? v(z, f) : v);

  /* Nome com sinal opcional (a estação, o banheiro) e a grafia japonesa embaixo. */
  function rotulo(c, o) {
    return {
      place(layout, geom, f) {
        if (f.geomType !== 1) return undefined;
        const z = layout.zoom, p = geom[0][0], ctx = layout.scratch;
        const tam = val(o.tam, z, f), linhas = [];
        const nome = o.semNome ? "" : f.props.n || "";
        if (!nome && !o.sinal) return undefined;
        if (nome) {
          const caixa = val(o.caixa, z, f) ? nome.toUpperCase() : nome;
          quebrar(caixa, o.quebra || 15).forEach((t) => linhas.push({ t, tam, fonte: `${val(o.peso, z, f) || 500} ${tam}px ${SANS}` }));
          if (o.japones && z >= o.japones && f.props.j) {
            const t2 = Math.max(9, tam - 1.5);
            linhas.push({ t: f.props.j, tam: t2, fonte: `400 ${t2}px ${JAPONES}`, fraco: true });
          }
        }
        let largura = 0, altura = 0;
        linhas.forEach((l) => { ctx.font = l.fonte; largura = Math.max(largura, ctx.measureText(l.t).width); altura += l.tam * 1.18; });
        const raio = o.sinal ? val(o.raio, z, f) : 0;
        const topo = o.sinal ? raio + 2 : -altura / 2;
        const meia = Math.max(largura / 2, raio) + 3;
        const caixa = { minX: p.x - meia, maxX: p.x + meia, minY: p.y + (o.sinal ? -raio - 2 : topo - 1), maxY: p.y + topo + altura + 1 };
        const cor = val(o.cor, z, f);
        return [{
          anchor: p, bboxes: [caixa],
          deduplicationKey: o.repete ? (nome || f.props.t) + "|" + f.props.t : undefined,
          deduplicationDistance: o.repete,
          draw(g) {
            g.globalAlpha = 1; g.lineJoin = "round"; g.textAlign = "center"; g.textBaseline = "alphabetic";
            if (o.sinal) o.sinal(g, raio, c, f);
            let y = topo;
            linhas.forEach((l) => {
              y += l.tam * 1.18;
              g.font = l.fonte;
              g.strokeStyle = c.halo; g.lineWidth = 3; g.strokeText(l.t, 0, y - l.tam * .24);
              g.fillStyle = l.fraco ? c.fraco : cor; g.fillText(l.t, 0, y - l.tam * .24);
            });
          }
        }];
      }
    };
  }

  function caixinha(g, r, cor, borda) {
    const c = r * .45;
    g.beginPath();
    g.moveTo(-r + c, -r); g.arcTo(r, -r, r, r, c); g.arcTo(r, r, -r, r, c); g.arcTo(-r, r, -r, -r, c); g.arcTo(-r, -r, r, -r, c);
    g.closePath(); g.fillStyle = cor; g.fill(); g.lineWidth = 1.4; g.strokeStyle = borda; g.stroke();
  }

  const SINAIS = {
    estacao(g, r, c) {
      caixinha(g, r, c.estacao, c.halo);
      if (r < 5) return;
      g.fillStyle = c.halo;
      g.fillRect(-r * .5, -r * .55, r, r * .72);
      g.fillStyle = c.estacao; g.fillRect(-r * .3, -r * .35, r * .6, r * .26);
      g.strokeStyle = c.halo; g.lineWidth = Math.max(1, r * .16);
      g.beginPath(); g.moveTo(-r * .3, r * .3); g.lineTo(-r * .5, r * .62); g.moveTo(r * .3, r * .3); g.lineTo(r * .5, r * .62); g.stroke();
    },
    ponto(g, r, c) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = c.verde; g.fill(); g.lineWidth = 1.2; g.strokeStyle = c.halo; g.stroke(); },
    loja(g, r, c) { g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = c.servico; g.fill(); g.lineWidth = 1.2; g.strokeStyle = c.halo; g.stroke(); },
    texto(t) {
      return (g, r, c) => {
        caixinha(g, r, c.fraco, c.halo);
        g.fillStyle = c.halo; g.font = `700 ${r * (t.length > 1 ? .98 : 1.4)}px ${SANS}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(t, 0, r * .08);
        g.textBaseline = "alphabetic";
      };
    },
    elevador(g, r, c) {
      caixinha(g, r, c.fraco, c.halo);
      g.fillStyle = c.halo; g.beginPath();
      g.moveTo(-r * .38, -r * .5); g.lineTo(-r * .72, r * .1); g.lineTo(-r * .04, r * .1);
      g.moveTo(r * .38, r * .5); g.lineTo(r * .72, -r * .1); g.lineTo(r * .04, -r * .1); g.fill();
    },
    armario(g, r, c) {
      caixinha(g, r, c.fraco, c.halo);
      g.fillStyle = c.halo; g.fillRect(-r * .5, -r * .08, r, r * .62);
      g.strokeStyle = c.halo; g.lineWidth = r * .2; g.beginPath(); g.arc(0, -r * .1, r * .32, Math.PI, 0); g.stroke();
    }
  };

  /* A ordem é a prioridade: quem vem antes fica com o espaço. */
  function regrasDeRotulo(c) {
    const de = (camada, filtro, simbolo, extra) => Object.assign({ dataLayer: camada, filter: filtro, symbolizer: simbolo }, extra);
    const porOrdem = (a, b) => (a.o || 0) - (b.o || 0);
    const relevante = (t, folga) => (z, f) => f.props.t === t && z > f.props.o + (folga || 0);
    const nomeNaLinha = (camada, tipos, minimo, tam, cor) => ({
      dataLayer: camada, filter: tipo(...tipos), minzoom: minimo,
      symbolizer: new PL.LineLabelSymbolizer({
        labelProps: ["n"], fill: cor, stroke: c.halo, width: 3, font: () => `500 ${tam}px ${SANS}`,
        maxLabelChars: 34, repeatDistance: 360, position: 2
      })
    });
    return [
      de("lugares", tipo("cidade"), rotulo(c, {
        tam: (z, f) => (f.props.g ? (z < 7 ? 12 : 15) : z < 10 ? 11 : 12.5), peso: (z, f) => (f.props.g ? 650 : 550), cor: c.texto, japones: 11, repete: 60
      }), { maxzoom: 13, sort: porOrdem }),
      de("pontos", tipo("estacao"), rotulo(c, {
        tam: (z) => (z < 14 ? 11 : 12), peso: 600, cor: c.estacao, japones: 15, repete: 110,
        sinal: SINAIS.estacao, raio: (z) => (z < 13 ? 2.6 : z < 15 ? 4 : z < 17 ? 6 : 8)
      }), { minzoom: 12 }),
      de("lugares", tipo("pais"), rotulo(c, { tam: 14, peso: 650, cor: c.fraco, caixa: true }), { maxzoom: 7 }),
      de("pontos", tipo("mar"), rotulo(c, { tam: (z) => (z < 8 ? 12 : 11), cor: c.mar, quebra: 12 }), { maxzoom: 14 }),
      de("pontos", tipo("aeroporto"), rotulo(c, { tam: 11.5, peso: 600, cor: c.texto, repete: 80 }), { minzoom: 9 }),
      de("pontos", tipo("pico"), rotulo(c, { tam: 11, cor: c.fraco, sinal: SINAIS.ponto, raio: 2.2 }), { minzoom: 10 }),
      de("pontos", relevante("visita"), rotulo(c, { tam: 11.5, peso: 550, cor: c.verde, sinal: SINAIS.ponto, raio: 2.8, japones: 17, repete: 90 }), { minzoom: 14, maxzoom: 15, sort: porOrdem }),
      de("pontos", relevante("templo"), rotulo(c, { tam: 11.5, peso: 550, cor: c.verde, sinal: SINAIS.ponto, raio: 2.8, japones: 17, repete: 90 }), { minzoom: 14, sort: porOrdem }),
      de("pontos", relevante("visita"), rotulo(c, { tam: 11.5, peso: 550, cor: c.verde, sinal: SINAIS.ponto, raio: 2.8, japones: 17, repete: 90 }), { minzoom: 16, sort: porOrdem }),
      de("lugares", tipo("bairro"), rotulo(c, { tam: (z) => (z < 15 ? 11 : 12), peso: 550, cor: c.fraco, japones: 15, repete: 200 }), { minzoom: 13, maxzoom: 16 }),
      de("pontos", relevante("parque"), rotulo(c, { tam: 11, cor: c.verde, japones: 17, repete: 120 }), { minzoom: 14, sort: porOrdem }),
      de("pontos", tipo("agua"), rotulo(c, { tam: 11, cor: c.mar, repete: 160 }), { minzoom: 11 }),
      nomeNaLinha("vias", ["expressa", "avenida"], 14, 11, c.rua),
      nomeNaLinha("vias", ["coletora"], 15, 11, c.rua),
      nomeNaLinha("trilhos", ["trem", "metro"], 15, 10.5, c.estacao),
      nomeNaLinha("vias", ["rua", "calcadao"], 16, 10.5, c.rua),
      de("pontos", tipo("banheiro"), rotulo(c, { semNome: true, sinal: SINAIS.texto("WC"), raio: 7, repete: 34 }), { minzoom: 17 }),
      de("pontos", tipo("elevador"), rotulo(c, { semNome: true, sinal: SINAIS.elevador, raio: 7, repete: 34 }), { minzoom: 17 }),
      de("pontos", tipo("armario"), rotulo(c, { semNome: true, sinal: SINAIS.armario, raio: 7, repete: 50 }), { minzoom: 17 }),
      de("pontos", tipo("hospital"), rotulo(c, { tam: 10.5, cor: c.fraco, sinal: SINAIS.texto("H"), raio: 7, repete: 80 }), { minzoom: 16 }),
      de("pontos", tipo("farmacia"), rotulo(c, { semNome: true, sinal: SINAIS.texto("+"), raio: 7, repete: 50 }), { minzoom: 17 }),
      de("pontos", tipo("conveniencia"), rotulo(c, { tam: 10.5, cor: c.servico, sinal: SINAIS.loja, raio: 2.6, repete: 40 }), { minzoom: 17 }),
      de("lugares", tipo("quarteirao"), rotulo(c, { tam: 10, peso: 400, cor: c.fraco, repete: 160 }), { minzoom: 17 })
    ];
  }

  /* ---------- camada do Leaflet ---------- */
  function camadaLocal(escuro) {
    const c = escuro ? ESCURO : CLARO;
    const camada = PL.leafletLayer({
      url: { getZxy: achar }, maxDataZoom: 15, maxZoom: 18, attribution: CREDITO,
      backgroundColor: c.agua, paintRules: regrasDePintura(c), labelRules: regrasDeRotulo(c),
      devicePixelRatio: Math.min(2, root.devicePixelRatio || 1), tileDelay: 1
    });
    camada.views.forEach((v) => { v.tileCache.source = { get: bloco }; });
    return camada;
  }

  function camadasEsri(escuro) {
    const url = (papel) => `https://services.arcgisonline.com/ArcGIS/rest/services/Canvas/World_${escuro ? "Dark" : "Light"}_Gray_${papel}/MapServer/tile/{z}/{y}/{x}`;
    return L.layerGroup([
      L.tileLayer(url("Base"), { maxNativeZoom: 16, maxZoom: 18, attribution: "© Esri" }),
      L.tileLayer(url("Reference"), { maxNativeZoom: 16, maxZoom: 18, zIndex: 2 })
    ]);
  }

  /* Põe a base no mapa. "tema" troca as cores; "refazer" pede de novo o que faltou sem rede. */
  function base(mapa, escuro, local) {
    let atual = null, tom = null;
    function tema(novo) {
      if (tom === !!novo && atual) return;
      tom = !!novo;
      const anterior = atual;
      atual = (local ? camadaLocal(tom) : camadasEsri(tom)).addTo(mapa);
      if (anterior) mapa.removeLayer(anterior);
    }
    tema(escuro);
    return { tema, local, refazer: () => { if (local) atual.redraw(); } };
  }

  /* Diz de onde o mapa destes pontos pode vir: "aparelho", "internet", "esri" ou "nada". */
  async function origem(pontos) {
    const mapas = lista();
    const quais = mapas.filter((m) => m.id === "geral" || pontos.some(([lat, lng]) =>
      lng > m.area[0] && lng < m.area[2] && lat > m.area[1] && lat < m.area[3]));
    if (!mapas.length || !root.pmtiles || !PL || location.protocol === "file:") return navigator.onLine === false ? "nada" : "esri";
    let faltam = 0;
    for (const m of quais) if (!(await guardado(m.arquivo))) faltam++;
    if (!faltam) return "aparelho";
    if (navigator.onLine === false) return "nada";
    try {
      await arquivo(quais[0]).getHeader();
      return "internet";
    } catch (e) {
      delete abertos[quais[0].id];
      return e instanceof TypeError ? "nada" : "esri";   // TypeError: a rede não respondeu
    }
  }

  /* ---------- pinos: nenhum cobre o outro ---------- */

  /* os botões, a régua e o crédito do mapa, em pixels contados do canto da caixa */
  function botoes(caixa) {
    const q = caixa.getBoundingClientRect();
    return [...caixa.querySelectorAll(".leaflet-control-zoom, .map-location-control, .map-distance-scale, .leaflet-control-attribution")]
      .map((n) => n.getBoundingClientRect()).filter((r) => r.width)
      .map((r) => [r.left - q.left, r.top - q.top, r.right - q.left, r.bottom - q.top]);
  }

  /* Recebe onde cada pino cairia na tela ({x, y, raio, peso}) e devolve onde ele fica: no lugar,
     se couber, ou ao lado, o mais perto possível. O menor peso escolhe primeiro. */
  function lugares(pinos, largura, altura, ocupados) {
    const FOLGA = 7, BORDA = 6, postos = [];
    const longe = (x, y, r, q) => Math.hypot(Math.max(q[0], Math.min(x, q[2])) - x, Math.max(q[1], Math.min(y, q[3])) - y) >= r;
    const livre = (x, y, r) => x - r >= BORDA && y - r >= BORDA && x + r <= largura - BORDA && y + r <= altura - BORDA &&
      postos.every((p) => Math.hypot(p.x - x, p.y - y) >= p.raio + r + FOLGA) && ocupados.every((q) => longe(x, y, r + 4, q));
    const saida = [];
    pinos.map((p, i) => i).sort((a, b) => pinos[a].peso - pinos[b].peso || a - b).forEach((i) => {
      const { x, y, raio } = pinos[i];
      let achou = null;
      if (x < -20 || y < -20 || x > largura + 20 || y > altura + 20 || livre(x, y, raio)) achou = { x, y };
      if (!achou) {
        // sai para o lado oposto ao dos vizinhos, para os fios não se cruzarem
        const perto = pinos.filter((v) => Math.hypot(v.x - x, v.y - y) < 70);
        const mx = perto.reduce((s, v) => s + v.x, 0) / perto.length, my = perto.reduce((s, v) => s + v.y, 0) / perto.length;
        const rumo = Math.hypot(x - mx, y - my) < 2 ? -Math.PI / 2 : Math.atan2(y - my, x - mx);
        for (let r = 26; r <= 240 && !achou; r += 12) {
          const n = Math.max(8, Math.round(2 * Math.PI * r / 22));
          for (let j = 0; j < n && !achou; j++) {
            const a = rumo + (j % 2 ? 1 : -1) * Math.ceil(j / 2) * 2 * Math.PI / n;
            const nx = x + r * Math.cos(a), ny = y + r * Math.sin(a);
            if (livre(nx, ny, raio)) achou = { x: nx, y: ny };
          }
        }
      }
      saida[i] = achou || { x, y };
      postos.push({ x: saida[i].x, y: saida[i].y, raio });
    });
    return saida;
  }

  root.JP27Mapa = { base, origem, botoes, lugares, LIMITES };
})(window);
