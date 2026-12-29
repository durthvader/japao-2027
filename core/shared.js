/* ==========================================================================
   Japão 2027 — Shared Runtime Helpers
   Inlined at build time by gerar_site.py (file://-safe, zero fetch).
   ========================================================================== */
(function (root) {
  'use strict';

  var THEME_KEY = 'jp27_theme';
  var LEGACY_KEYS = ['jp27tema', 'tema-japao'];
  var themeListeners = [];
  var printBound = false;
  var systemMedia = typeof root.matchMedia === 'function'
    ? root.matchMedia('(prefers-color-scheme: dark)')
    : null;

  function readStorage(key) {
    try {
      return root.localStorage ? root.localStorage.getItem(key) : null;
    } catch (e) {
      return null;
    }
  }

  function writeStorage(key, val) {
    try {
      if (!root.localStorage) return;
      if (val === null) root.localStorage.removeItem(key);
      else root.localStorage.setItem(key, val);
    } catch (e) {
      // Ignore storage errors in private / restricted file:// contexts
    }
  }

  function getStoredTheme() {
    var v = readStorage(THEME_KEY);
    if (v === 'light' || v === 'dark') return v;
    for (var i = 0; i < LEGACY_KEYS.length; i++) {
      var legacy = readStorage(LEGACY_KEYS[i]);
      if (legacy === 'light' || legacy === 'dark') return legacy;
    }
    return null;
  }

  function getSystemTheme() {
    return systemMedia && systemMedia.matches ? 'dark' : 'light';
  }

  function getResolvedTheme() {
    var attr = document.documentElement.getAttribute('data-theme');
    if (attr === 'light' || attr === 'dark') return attr;
    return getStoredTheme() || getSystemTheme();
  }

  function syncColorSchemeMeta(mode) {
    var meta = document.querySelector('meta[name="color-scheme"]');
    if (!meta) return;
    meta.setAttribute('content', mode === 'light' || mode === 'dark' ? mode : 'light dark');
  }

  /* A barra de status do celular acompanha o tema escolhido na página. */
  function syncThemeColorMeta(mode) {
    var metas = document.querySelectorAll('meta[name="theme-color"]');
    var cores = {};
    for (var i = 0; i < metas.length; i++) {
      var m = metas[i];
      if (!m.getAttribute('data-cor')) m.setAttribute('data-cor', m.getAttribute('content'));
      cores[/dark/.test(m.getAttribute('media') || '') ? 'dark' : 'light'] = m.getAttribute('data-cor');
    }
    for (var j = 0; j < metas.length; j++) {
      metas[j].setAttribute('content', cores[mode] || metas[j].getAttribute('data-cor'));
    }
  }

  function resolveElements(target) {
    var base = Array.prototype.slice.call(
      document.querySelectorAll('#themeBtn, #themeBtnMobile, [data-theme-toggle]')
    );
    if (!target) return base;
    var extra = [];
    if (typeof target === 'string') {
      extra = Array.prototype.slice.call(document.querySelectorAll(target));
    } else if (target.length !== undefined && !target.nodeType) {
      extra = Array.prototype.slice.call(target).filter(Boolean);
    } else if (target.nodeType === 1) {
      extra = [target];
    }
    var seen = [];
    var all = extra.concat(base);
    for (var i = 0; i < all.length; i++) {
      if (all[i] && seen.indexOf(all[i]) === -1) seen.push(all[i]);
    }
    return seen;
  }

  function updateThemeButtons(target) {
    var resolved = getResolvedTheme();
    var isDark = resolved === 'dark';
    var nextLabel = isDark ? 'Ativar tema claro' : 'Ativar tema escuro';
    var shortLabel = isDark ? 'Tema claro' : 'Tema escuro';
    var btns = resolveElements(target);
    for (var i = 0; i < btns.length; i++) {
      var btn = btns[i];
      btn.setAttribute('aria-pressed', isDark ? 'true' : 'false');
      btn.setAttribute('aria-label', nextLabel);
      var lbl = btn.querySelector('[data-theme-label]');
      if (lbl) lbl.textContent = shortLabel;
    }
  }

  function notifyThemeChange(resolved) {
    for (var i = 0; i < themeListeners.length; i++) {
      try {
        themeListeners[i](resolved);
      } catch (e) {
        // Keep other listeners running
      }
    }
  }

  function applyTheme(theme, options) {
    var opts = options || {};
    var persist = opts.persist !== false;
    var docEl = document.documentElement;
    var resolved;

    if (theme === 'light' || theme === 'dark') {
      docEl.setAttribute('data-theme', theme);
      syncColorSchemeMeta(theme);
      syncThemeColorMeta(theme);
      resolved = theme;
      if (persist) {
        writeStorage(THEME_KEY, theme);
        for (var i = 0; i < LEGACY_KEYS.length; i++) {
          writeStorage(LEGACY_KEYS[i], theme);
        }
      }
    } else {
      docEl.removeAttribute('data-theme');
      syncColorSchemeMeta('light dark');
      syncThemeColorMeta(null);
      resolved = getSystemTheme();
      if (persist) {
        writeStorage(THEME_KEY, null);
        for (var j = 0; j < LEGACY_KEYS.length; j++) {
          writeStorage(LEGACY_KEYS[j], null);
        }
      }
    }

    updateThemeButtons(opts.buttons);
    if (opts.notify !== false) notifyThemeChange(resolved);
    return resolved;
  }

  function toggleTheme(options) {
    var next = getResolvedTheme() === 'dark' ? 'light' : 'dark';
    return applyTheme(next, options);
  }

  function onThemeChange(fn) {
    if (typeof fn !== 'function') return function () {};
    themeListeners.push(fn);
    return function () {
      var idx = themeListeners.indexOf(fn);
      if (idx >= 0) themeListeners.splice(idx, 1);
    };
  }

  function bindThemeToggle(target, onChange) {
    if (typeof onChange === 'function') onThemeChange(onChange);

    var stored = getStoredTheme();
    if (stored) {
      applyTheme(stored, { persist: false, notify: false, buttons: target });
    } else {
      updateThemeButtons(target);
    }

    var btns = resolveElements(target);
    for (var i = 0; i < btns.length; i++) {
      var btn = btns[i];
      if (btn.getAttribute('data-jp27-theme-bound') === '1') continue;
      btn.setAttribute('data-jp27-theme-bound', '1');
      btn.addEventListener('click', function () {
        toggleTheme();
      });
    }
  }

  function isMapDisclosure(el) {
    if (!el) return false;
    if (el.id === 'day-map-disclosure') return true;
    if (el.classList && el.classList.contains('day-map-disclosure')) return true;
    return el.getAttribute('data-print-ignore') === 'true';
  }

  function initPrintDisclosures() {
    if (printBound) return;
    printBound = true;

    var openedForPrint = [];

    root.addEventListener('beforeprint', function () {
      openedForPrint = [];
      var details = document.querySelectorAll('details');
      for (var i = 0; i < details.length; i++) {
        var d = details[i];
        if (isMapDisclosure(d)) continue;
        if (!d.open) {
          d.open = true;
          openedForPrint.push(d);
        }
      }
    });

    root.addEventListener('afterprint', function () {
      for (var i = 0; i < openedForPrint.length; i++) {
        openedForPrint[i].open = false;
      }
      openedForPrint = [];
    });
  }

  function initMoreDrawer() {
    var btn = document.getElementById('moreNavBtn');
    var drawer = document.getElementById('mobile-more-drawer');
    if (!btn || !drawer) return null;

    if (btn.getAttribute('data-jp27-drawer-bound') === '1') {
      return { open: openDrawer, close: closeDrawer };
    }
    btn.setAttribute('data-jp27-drawer-bound', '1');

    var backdrop = document.getElementById('moreDrawerBackdrop');
    var closeBtn = document.getElementById('moreDrawerClose');
    var desktopMq = typeof root.matchMedia === 'function'
      ? root.matchMedia('(min-width: 900px)')
      : null;

    function setBackgroundInert(flag) {
      var targets = document.querySelectorAll('.shell, .bottom-nav, .sidebar');
      for (var i = 0; i < targets.length; i++) {
        if ('inert' in targets[i]) {
          targets[i].inert = !!flag;
        }
      }
    }

    function getFocusable() {
      var nodes = drawer.querySelectorAll(
        'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'
      );
      var visible = [];
      for (var i = 0; i < nodes.length; i++) {
        var n = nodes[i];
        if (!n.hidden && (!n.closest || !n.closest('[hidden]'))) {
          visible.push(n);
        }
      }
      return visible;
    }

    function isOpen() {
      return !drawer.hidden;
    }

    function openDrawer() {
      if (isOpen()) return;
      drawer.hidden = false;
      if (backdrop) backdrop.hidden = false;
      btn.setAttribute('aria-expanded', 'true');
      if (document.body) document.body.classList.add('more-drawer-open');
      setBackgroundInert(true);

      var focusTarget = closeBtn || getFocusable()[0];
      if (focusTarget && typeof focusTarget.focus === 'function') {
        focusTarget.focus({ preventScroll: true });
      }
    }

    function closeDrawer(restoreFocus) {
      if (!isOpen()) return;
      drawer.hidden = true;
      if (backdrop) backdrop.hidden = true;
      btn.setAttribute('aria-expanded', 'false');
      if (document.body) document.body.classList.remove('more-drawer-open');
      setBackgroundInert(false);

      if (restoreFocus !== false && btn.isConnected && (!desktopMq || !desktopMq.matches)) {
        btn.focus({ preventScroll: true });
      }
    }

    btn.addEventListener('click', function () {
      if (isOpen()) closeDrawer(true);
      else openDrawer();
    });

    if (closeBtn) {
      closeBtn.addEventListener('click', function () {
        closeDrawer(true);
      });
    }

    if (backdrop) {
      backdrop.addEventListener('click', function () {
        closeDrawer(true);
      });
    }

    drawer.addEventListener('click', function (ev) {
      var link = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
      if (link) closeDrawer(false);
    });

    document.addEventListener('keydown', function (ev) {
      if (!isOpen()) return;
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closeDrawer(true);
        return;
      }
      if (ev.key === 'Tab' && !ev.altKey && !ev.ctrlKey && !ev.metaKey) {
        var items = getFocusable();
        if (!items.length) return;
        var first = items[0];
        var last = items[items.length - 1];
        if (ev.shiftKey && document.activeElement === first) {
          ev.preventDefault();
          last.focus();
        } else if (!ev.shiftKey && document.activeElement === last) {
          ev.preventDefault();
          first.focus();
        }
      }
    });

    root.addEventListener('beforeprint', function () {
      closeDrawer(false);
    });

    if (desktopMq && typeof desktopMq.addEventListener === 'function') {
      desktopMq.addEventListener('change', function (ev) {
        if (ev.matches) closeDrawer(false);
      });
    }

    return { open: openDrawer, close: closeDrawer };
  }

  function initTopbarActions() {
    var printBtns = document.querySelectorAll('[data-print-btn]');
    for (var i = 0; i < printBtns.length; i++) {
      var pb = printBtns[i];
      if (pb.getAttribute('data-jp27-print-bound') === '1') continue;
      pb.setAttribute('data-jp27-print-bound', '1');
      pb.addEventListener('click', function () {
        if (typeof root.print === 'function') root.print();
      });
    }

    function updateOnlineState() {
      var online = root.navigator ? root.navigator.onLine !== false : true;
      var nodes = document.querySelectorAll('[data-online-state]');
      for (var j = 0; j < nodes.length; j++) {
        nodes[j].classList.toggle('offline', !online);
        var lbl = nodes[j].querySelector('[data-online-label]');
        if (lbl) lbl.textContent = online ? 'Roteiro disponível' : 'Sem conexão';
      }
    }

    root.addEventListener('online', updateOnlineState);
    root.addEventListener('offline', updateOnlineState);
    updateOnlineState();
  }

  /* ========================================================================
     Fullscreen Photo Viewer (<dialog class="photo-viewer">)
     ======================================================================== */

  var photoRegistry = Object.create(null);
  var photoViewerBound = false;
  var photoDialog = null;
  var photoLastTrigger = null;

  function registerPhoto(id, info) {
    if (typeof id === 'object' && id !== null && info === undefined) {
      var keys = Object.keys(id);
      for (var i = 0; i < keys.length; i++) {
        if (id[keys[i]]) photoRegistry[String(keys[i])] = id[keys[i]];
      }
      return;
    }
    if (id !== undefined && id !== null && info) {
      photoRegistry[String(id)] = info;
    }
  }

  const apoios = new Map();
  function fotoSrc(f) {
    return f.externa || 'fotos/' + f.arq;
  }

  // A miniatura, a ampliação e os créditos precisam acompanhar a mesma imagem.
  function imgFoto(f, esc) {
    if (!f.externa) return 'src="fotos/' + esc(f.arq) + '"';
    apoios.set(f.arq, f.apoio);
    return 'src="' + esc(f.externa) + '" referrerpolicy="no-referrer" data-apoio="' + esc(f.arq) + '"';
  }
  document.addEventListener('error', function (ev) {
    const img = ev.target;
    const arq = img.dataset?.apoio;
    const apoio = apoios.get(arq);
    if (!apoio) return;
    delete img.dataset.apoio;
    img.src = 'fotos/' + arq;
    img.alt = apoio.nota;
    const botao = img.closest('[data-photo-src]');
    if (!botao) return;
    botao.dataset.photoSrc = img.getAttribute('src');
    for (const campo of ['nota', 'pagina', 'autor', 'lic', 'licurl']) {
      botao.setAttribute('data-photo-' + campo, apoio[campo]);
    }
    const bloco = botao.closest('figure') || botao.parentElement;
    const credito = bloco.querySelector('.photo-credit');
    const nota = bloco.querySelector('.fig-nota');
    if (nota) nota.textContent = apoio.nota;
    if (credito) {
      renderPhotoCredit(credito, apoio);
      if (!nota) credito.prepend(apoio.nota + '. ');
    }
  }, true);

  function extractPhotoInfo(trigger) {
    var id = trigger.getAttribute('data-photo-id');
    var stored = id && photoRegistry[id] ? photoRegistry[id] : {};
    var img = trigger.querySelector('img');

    var src = trigger.getAttribute('data-photo-src') ||
      stored.src ||
      (img ? (img.getAttribute('data-full-src') || img.currentSrc || img.getAttribute('src')) : '');

    var title = trigger.getAttribute('data-photo-title') ||
      stored.title ||
      (img ? img.getAttribute('alt') : '') ||
      trigger.getAttribute('aria-label') ||
      '';

    return {
      src: src || '',
      title: title || '',
      autor: trigger.getAttribute('data-photo-autor') || stored.autor || '',
      lic: trigger.getAttribute('data-photo-lic') || stored.lic || '',
      licurl: trigger.getAttribute('data-photo-licurl') || stored.licurl || '',
      pagina: trigger.getAttribute('data-photo-pagina') || stored.pagina || '',
      nota: trigger.getAttribute('data-photo-nota') || stored.nota || ''
    };
  }

  function isSafeHref(url) {
    if (!url || typeof url !== 'string') return false;
    var trimmed = url.trim();
    return /^https?:\/\//i.test(trimmed);
  }

  function ensurePhotoDialog() {
    if (photoDialog && photoDialog.isConnected) return photoDialog;

    var dlg = document.createElement('dialog');
    dlg.className = 'photo-viewer';
    dlg.setAttribute('aria-label', 'Visualizador de foto');

    var fig = document.createElement('figure');
    fig.className = 'photo-viewer-figure';

    var closeBtn = document.createElement('button');
    closeBtn.type = 'button';
    closeBtn.className = 'photo-viewer-close';
    closeBtn.setAttribute('aria-label', 'Fechar foto');
    closeBtn.innerHTML = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M18 6L6 18M6 6l12 12"/></svg>';

    var stage = document.createElement('div');
    stage.className = 'photo-viewer-stage';

    var stageImg = document.createElement('img');
    stageImg.alt = '';
    stageImg.decoding = 'async';
    stage.appendChild(stageImg);

    var caption = document.createElement('figcaption');
    var titleEl = document.createElement('p');
    titleEl.className = 'photo-viewer-title';
    var noteEl = document.createElement('p');
    noteEl.className = 'photo-viewer-note';
    noteEl.hidden = true;
    var creditEl = document.createElement('p');
    creditEl.className = 'photo-viewer-credit';
    creditEl.hidden = true;

    caption.appendChild(titleEl);
    caption.appendChild(noteEl);
    caption.appendChild(creditEl);

    fig.appendChild(closeBtn);
    fig.appendChild(stage);
    fig.appendChild(caption);
    dlg.appendChild(fig);
    document.body.appendChild(dlg);

    var backdropDown = false;

    function getDialogFocusable() {
      var nodes = dlg.querySelectorAll('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])');
      var list = [];
      for (var i = 0; i < nodes.length; i++) {
        var el = nodes[i];
        if (!el.hidden && (!el.closest || !el.closest('[hidden]'))) {
          list.push(el);
        }
      }
      return list;
    }

    function cleanupViewerState() {
      document.documentElement.classList.remove('photo-viewer-open');
      document.documentElement.classList.remove('photo-viewer-scrollbar');
      var toFocus = photoLastTrigger;
      photoLastTrigger = null;
      if (toFocus && toFocus.isConnected && typeof toFocus.focus === 'function') {
        try {
          toFocus.focus({ preventScroll: true });
        } catch (e) {
          toFocus.focus();
        }
      }
    }

    function closeViewer() {
      if (!dlg.open) {
        cleanupViewerState();
        return;
      }
      if (typeof dlg.close === 'function') {
        dlg.close();
      } else {
        dlg.removeAttribute('open');
        cleanupViewerState();
      }
    }

    closeBtn.addEventListener('click', function () {
      closeViewer();
    });

    dlg.addEventListener('pointerdown', function (ev) {
      backdropDown = ev.target === dlg;
    });

    dlg.addEventListener('click', function (ev) {
      if (backdropDown && ev.target === dlg) {
        closeViewer();
      }
      backdropDown = false;
    });

    dlg.addEventListener('cancel', function (ev) {
      ev.preventDefault();
      closeViewer();
    });

    dlg.addEventListener('close', function () {
      cleanupViewerState();
    });

    dlg.addEventListener('keydown', function (ev) {
      if (!dlg.open) return;
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closeViewer();
        return;
      }
      if (ev.key === 'Tab' && !ev.altKey && !ev.ctrlKey && !ev.metaKey) {
        var focusables = getDialogFocusable();
        if (!focusables.length) return;
        var first = focusables[0];
        var last = focusables[focusables.length - 1];
        if (ev.shiftKey && document.activeElement === first) {
          ev.preventDefault();
          last.focus();
        } else if (!ev.shiftKey && document.activeElement === last) {
          ev.preventDefault();
          first.focus();
        }
      }
    });

    dlg._jp27Parts = {
      closeBtn: closeBtn,
      img: stageImg,
      titleEl: titleEl,
      noteEl: noteEl,
      creditEl: creditEl,
      closeViewer: closeViewer
    };

    photoDialog = dlg;
    return dlg;
  }

  function renderPhotoCredit(creditEl, info) {
    while (creditEl.firstChild) creditEl.removeChild(creditEl.firstChild);

    var hasParts = false;
    function appendSep() {
      if (!hasParts) return;
      var sep = document.createElement('span');
      sep.setAttribute('aria-hidden', 'true');
      sep.textContent = '·';
      creditEl.appendChild(sep);
    }

    if (info.autor) {
      var authorSpan = document.createElement('span');
      authorSpan.textContent = 'Foto: ' + info.autor;
      creditEl.appendChild(authorSpan);
      hasParts = true;
    }

    if (info.lic) {
      appendSep();
      if (isSafeHref(info.licurl)) {
        var licLink = document.createElement('a');
        licLink.href = info.licurl;
        licLink.target = '_blank';
        licLink.rel = 'noopener noreferrer';
        licLink.textContent = info.lic;
        creditEl.appendChild(licLink);
      } else {
        var licSpan = document.createElement('span');
        licSpan.textContent = info.lic;
        creditEl.appendChild(licSpan);
      }
      hasParts = true;
    }

    if (isSafeHref(info.pagina)) {
      appendSep();
      var pageLink = document.createElement('a');
      pageLink.href = info.pagina;
      pageLink.target = '_blank';
      pageLink.rel = 'noopener noreferrer';
      pageLink.textContent = info.pagina.includes('commons.wikimedia.org/') ? 'Fonte no Wikimedia Commons' : 'Foto da bilheteria';
      creditEl.appendChild(pageLink);
      hasParts = true;
    }

    creditEl.hidden = !hasParts;
  }

  function openPhotoViewer(info, trigger) {
    if (!info || !info.src) return;
    var dlg = ensurePhotoDialog();
    var parts = dlg._jp27Parts;

    photoLastTrigger = trigger || document.activeElement;
    parts.img.referrerPolicy = 'no-referrer';
    parts.img.src = info.src;
    parts.img.alt = info.title || '';
    parts.titleEl.textContent = info.title || '';
    parts.titleEl.hidden = !info.title;

    if (info.nota) {
      parts.noteEl.textContent = info.nota;
      parts.noteEl.hidden = false;
    } else {
      parts.noteEl.textContent = '';
      parts.noteEl.hidden = true;
    }

    renderPhotoCredit(parts.creditEl, info);

    var docEl = document.documentElement;
    if (root.innerWidth > docEl.clientWidth) {
      docEl.classList.add('photo-viewer-scrollbar');
    }
    docEl.classList.add('photo-viewer-open');

    if (!dlg.open) {
      if (typeof dlg.showModal === 'function') {
        dlg.showModal();
      } else {
        dlg.setAttribute('open', '');
      }
    }

    try {
      parts.closeBtn.focus({ preventScroll: true });
    } catch (e) {
      parts.closeBtn.focus();
    }
  }

  function initPhotoViewer() {
    if (photoViewerBound) return;
    photoViewerBound = true;

    document.addEventListener('click', function (ev) {
      if (!ev || ev.defaultPrevented) return;
      if (ev.button !== undefined && ev.button !== 0) return;
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
      var target = ev.target;
      var trigger = target && target.closest ? target.closest('.photo-trigger') : null;
      if (!trigger) return;

      var info = extractPhotoInfo(trigger);
      if (!info.src) return;

      ev.preventDefault();
      ev.stopPropagation();
      openPhotoViewer(info, trigger);
    }, true);

    root.addEventListener('beforeprint', function () {
      if (photoDialog && photoDialog._jp27Parts) {
        photoDialog._jp27Parts.closeViewer();
      }
    });
  }

  /* ========================================================================
     Mapa: bibliotecas em app/lib e desenho em app/mapa.js, só quando um mapa abre
     ======================================================================== */

  var mapaPronto = null;

  function carregarMapa() {
    if (mapaPronto) return mapaPronto;
    var libs = (root.JP27_MAPAS && root.JP27_MAPAS.libs) || {};

    function inserir(tag, endereco, arq) {
      return new Promise(function (ok, falhou) {
        var n = document.createElement(tag);
        if (tag === 'link') n.rel = 'stylesheet';
        n[endereco] = arq + '?v=' + (libs[arq] || '');
        n.onload = ok;
        n.onerror = function () {
          n.remove();
          falhou(new Error(arq));
        };
        // o CSS da biblioteca entra antes do CSS do site, que ajusta alguns controles
        if (tag === 'link') document.head.insertBefore(n, document.head.firstChild);
        else document.head.appendChild(n);
      });
    }

    mapaPronto = Promise.all([
      inserir('link', 'href', 'app/lib/leaflet.css'),
      inserir('script', 'src', 'app/lib/leaflet.js'),
      inserir('script', 'src', 'app/lib/pmtiles.js'),
      inserir('script', 'src', 'app/lib/protomaps-leaflet.js')
    ]).then(function () {
      return inserir('script', 'src', 'app/mapa.js');
    }).then(function () {
      return root.JP27Mapa;
    });
    mapaPronto.catch(function () { mapaPronto = null; });
    return mapaPronto;
  }

  /* ========================================================================
     Leaflet Map Enhancements (Scale + GPS Location Control)
     ======================================================================== */

  function stopLeafletEventPropagation(el) {
    if (!el) return;
    if (root.L && root.L.DomEvent) {
      if (typeof root.L.DomEvent.disableClickPropagation === 'function') {
        root.L.DomEvent.disableClickPropagation(el);
      }
      if (typeof root.L.DomEvent.disableScrollPropagation === 'function') {
        root.L.DomEvent.disableScrollPropagation(el);
      }
    }
    var evs = ['pointerdown', 'mousedown', 'touchstart', 'wheel', 'click', 'dblclick'];
    for (var i = 0; i < evs.length; i++) {
      el.addEventListener(evs[i], function (ev) {
        ev.stopPropagation();
      });
    }
  }

  /* Leva o mapa até o marcador e centraliza o balão com o pino, para o balão aparecer inteiro. */
  function mostrarNoMapa(map, marcador, zoom) {
    var balao = marcador.getPopup(), sobe = 0;
    if (balao) {
      balao.options.autoPan = false;   // o destino abaixo já conta a altura do balão
      marcador.openPopup();
      sobe = (balao.getElement().offsetHeight + 20) / 2;
      balao.options.autoPan = true;
    }
    var destino = map.project(marcador.getLatLng(), zoom).subtract([0, sobe]);
    var parado = !!root.matchMedia && root.matchMedia('(prefers-reduced-motion: reduce)').matches;
    map.flyTo(map.unproject(destino, zoom), zoom, { animate: !parado, duration: 0.5 });
  }

  function attachMapEnhancements(map, containerEl, detailsEl) {
    var noop = {
      destroy: function () {},
      stopLocation: function () {}
    };
    if (typeof root.L === 'undefined' || !map || !containerEl) return noop;

    if (containerEl._jp27MapEnhancements) {
      if (containerEl._jp27MapEnhancements.map === map) {
        return containerEl._jp27MapEnhancements.api;
      }
      containerEl._jp27MapEnhancements.api.destroy();
    }

    var L = root.L;
    var destroyed = false;
    var isWatching = false;
    var watchId = null;
    var locationMarker = null;
    var accuracyCircle = null;
    var statusTimer = null;

    // 1. Transparent metric distance scale
    var scaleControl = null;
    if (L.control && typeof L.control.scale === 'function') {
      scaleControl = L.control.scale({
        position: 'bottomleft',
        metric: true,
        imperial: false,
        maxWidth: 110
      }).addTo(map);
      var scaleEl = typeof scaleControl.getContainer === 'function'
        ? scaleControl.getContainer()
        : null;
      if (scaleEl) {
        scaleEl.classList.add('map-distance-scale');
        scaleEl.setAttribute('role', 'group');
        scaleEl.setAttribute('aria-label', 'Escala de distância');
        scaleEl.setAttribute('title', 'A escala acompanha o zoom do mapa');
      }
    }

    // 2. GPS crosshair control & status pill
    var controlWrap = document.createElement('div');
    controlWrap.className = 'map-location-control';

    var locBtn = document.createElement('button');
    locBtn.type = 'button';
    locBtn.className = 'map-location-button';
    locBtn.setAttribute('aria-pressed', 'false');
    locBtn.setAttribute('aria-label', 'Mostrar minha localização');
    locBtn.setAttribute('title', 'Mostrar minha localização');
    locBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>';
    controlWrap.appendChild(locBtn);

    var statusEl = document.createElement('div');
    statusEl.className = 'map-location-status';
    statusEl.setAttribute('role', 'status');
    statusEl.setAttribute('aria-live', 'polite');
    statusEl.setAttribute('aria-atomic', 'true');
    statusEl.hidden = true;

    stopLeafletEventPropagation(controlWrap);
    stopLeafletEventPropagation(statusEl);

    containerEl.appendChild(controlWrap);
    containerEl.appendChild(statusEl);

    function clearStatusTimer() {
      if (statusTimer !== null) {
        root.clearTimeout(statusTimer);
        statusTimer = null;
      }
    }

    function hideStatus() {
      clearStatusTimer();
      statusEl.hidden = true;
      statusEl.textContent = '';
      statusEl.classList.remove('is-error', 'is-warning');
    }

    function showStatus(text, opts) {
      if (destroyed) return;
      var o = opts || {};
      clearStatusTimer();
      statusEl.classList.remove('is-error', 'is-warning');
      if (o.tone === 'error') statusEl.classList.add('is-error');
      else if (o.tone === 'warning') statusEl.classList.add('is-warning');
      statusEl.textContent = text;
      statusEl.hidden = false;
      if (o.autoHideMs && o.autoHideMs > 0) {
        statusTimer = root.setTimeout(function () {
          statusTimer = null;
          if (!destroyed) hideStatus();
        }, o.autoHideMs);
      }
    }

    function removeLocationLayers() {
      if (locationMarker) {
        try {
          map.removeLayer(locationMarker);
        } catch (e) {
          // Ignore if map was already torn down
        }
        locationMarker = null;
      }
      if (accuracyCircle) {
        try {
          map.removeLayer(accuracyCircle);
        } catch (e) {
          // Ignore if map was already torn down
        }
        accuracyCircle = null;
      }
    }

    function stopLocation(keepStatus) {
      if (watchId !== null && root.navigator && root.navigator.geolocation) {
        try {
          root.navigator.geolocation.clearWatch(watchId);
        } catch (e) {
          // Ignore clearWatch errors
        }
        watchId = null;
      }
      isWatching = false;
      locBtn.setAttribute('aria-pressed', 'false');
      locBtn.setAttribute('aria-label', 'Mostrar minha localização');
      locBtn.setAttribute('title', 'Mostrar minha localização');
      locBtn.classList.remove('is-loading');
      removeLocationLayers();
      if (!keepStatus) hideStatus();
    }

    function onPosition(pos) {
      if (destroyed || !isWatching || !pos || !pos.coords) return;
      locBtn.classList.remove('is-loading');

      var lat = pos.coords.latitude;
      var lng = pos.coords.longitude;
      var accuracy = typeof pos.coords.accuracy === 'number' && isFinite(pos.coords.accuracy)
        ? Math.max(0, Math.round(pos.coords.accuracy))
        : 0;

      if (!locationMarker) {
        locationMarker = L.marker([lat, lng], {
          icon: L.divIcon({
            className: 'map-current-location-dot',
            iconSize: [19, 19],
            iconAnchor: [9.5, 9.5]
          }),
          interactive: false,
          keyboard: false,
          zIndexOffset: 1500
        }).addTo(map);
      } else {
        locationMarker.setLatLng([lat, lng]);
      }

      if (accuracy > 0) {
        if (!accuracyCircle) {
          accuracyCircle = L.circle([lat, lng], {
            radius: accuracy,
            interactive: false,
            color: '#176bea',
            weight: 1,
            opacity: 0.45,
            fillColor: '#176bea',
            fillOpacity: 0.12
          }).addTo(map);
        } else {
          accuracyCircle.setLatLng([lat, lng]);
          accuracyCircle.setRadius(accuracy);
        }
      } else if (accuracyCircle) {
        try {
          map.removeLayer(accuracyCircle);
        } catch (e) {
          // Ignore
        }
        accuracyCircle = null;
      }

      var bounds = typeof map.getBounds === 'function' ? map.getBounds() : null;
      var inBounds = bounds && typeof bounds.contains === 'function'
        ? bounds.contains([lat, lng])
        : true;

      if (inBounds) {
        var inMsg = accuracy > 0
          ? 'Sua localização aparece no mapa (precisão de cerca de ' + accuracy + ' m).'
          : 'Sua localização aparece no mapa.';
        showStatus(inMsg, { autoHideMs: 6000 });
      } else {
        showStatus('Sua localização está fora da área exibida. O mapa continua mostrando o roteiro.', {
          tone: 'warning'
        });
      }
    }

    function onPositionError(err) {
      if (destroyed) return;
      var code = err && typeof err.code === 'number' ? err.code : 0;
      var msg = 'Não foi possível obter sua localização agora.';
      if (code === 1) {
        msg = 'Permissão de localização recusada. Libere o acesso no navegador para ver sua posição.';
      } else if (code === 3) {
        msg = 'A busca pela localização excedeu o tempo limite. Tente novamente.';
      }
      stopLocation(true);
      showStatus(msg, { tone: 'error', autoHideMs: 7000 });
    }

    function startLocation() {
      if (root.isSecureContext === false) {
        showStatus('A localização exige conexão segura (HTTPS). O mapa continua mostrando o roteiro.', {
          tone: 'error',
          autoHideMs: 7000
        });
        return;
      }
      if (!root.navigator || !root.navigator.geolocation || typeof root.navigator.geolocation.watchPosition !== 'function') {
        showStatus('Este navegador não oferece localização. O mapa continua mostrando o roteiro.', {
          tone: 'error',
          autoHideMs: 7000
        });
        return;
      }

      isWatching = true;
      locBtn.setAttribute('aria-pressed', 'true');
      locBtn.setAttribute('aria-label', 'Ocultar minha localização');
      locBtn.setAttribute('title', 'Ocultar minha localização');
      locBtn.classList.add('is-loading');
      showStatus('Buscando sua localização...');

      try {
        watchId = root.navigator.geolocation.watchPosition(
          onPosition,
          onPositionError,
          { enableHighAccuracy: true, maximumAge: 10000, timeout: 15000 }
        );
      } catch (e) {
        stopLocation(true);
        showStatus('Não foi possível obter sua localização agora.', { tone: 'error', autoHideMs: 7000 });
      }
    }

    locBtn.addEventListener('click', function () {
      if (isWatching) stopLocation(false);
      else startLocation();
    });

    function onDetailsToggle() {
      if (detailsEl && !detailsEl.open) {
        stopLocation(false);
      }
    }

    function onVisibilityChange() {
      if (document.hidden) {
        stopLocation(false);
      }
    }

    function onPageHide() {
      stopLocation(false);
    }

    if (detailsEl && typeof detailsEl.addEventListener === 'function') {
      detailsEl.addEventListener('toggle', onDetailsToggle);
    }
    document.addEventListener('visibilitychange', onVisibilityChange);
    root.addEventListener('pagehide', onPageHide);

    function destroy() {
      if (destroyed) return;
      destroyed = true;
      stopLocation(false);
      if (detailsEl && typeof detailsEl.removeEventListener === 'function') {
        detailsEl.removeEventListener('toggle', onDetailsToggle);
      }
      document.removeEventListener('visibilitychange', onVisibilityChange);
      root.removeEventListener('pagehide', onPageHide);
      if (scaleControl) {
        try {
          scaleControl.remove();
        } catch (e) {
          // Ignore if map was already torn down
        }
        scaleControl = null;
      }
      if (controlWrap.parentNode) controlWrap.parentNode.removeChild(controlWrap);
      if (statusEl.parentNode) statusEl.parentNode.removeChild(statusEl);
      if (containerEl._jp27MapEnhancements && containerEl._jp27MapEnhancements.map === map) {
        delete containerEl._jp27MapEnhancements;
      }
    }

    var api = {
      destroy: destroy,
      stopLocation: function () {
        stopLocation(false);
      }
    };

    containerEl._jp27MapEnhancements = { map: map, api: api };
    return api;
  }

  // A escolha dos dois dias acontece antes de montar os mapas, cartões,
  // contagens de ingressos e a navegação. Tudo já está no próprio HTML.
  function programaOsaka(parque, dados, geo, fotos) {
    const chave = 'jp27_osaka_2027';
    const local = root.location.protocol === 'file:';
    const parametro = new URL(root.location.href).searchParams.get('osaka');
    const informado = parametro === 'universal' || parametro === 'padrao';
    const plano = informado ? parametro : readStorage(chave) === 'universal' ? 'universal' : 'padrao';
    const ativo = plano === 'universal';
    if (informado) writeStorage(chave, plano);

    function substituir(destino, origem) {
      Object.keys(destino).forEach(k => { delete destino[k]; });
      Object.assign(destino, origem);
    }

    if (ativo) {
      if (parque.dia) {
        substituir(dados, parque.dia);
        substituir(geo, parque.geo);
        substituir(fotos, parque.fotos);
        document.title = geo.titulo;
        document.querySelector('.day-hero h1').textContent = geo.titulo;
        document.getElementById('day-map').setAttribute('aria-label', 'Mapa de ' + geo.titulo);
      } else {
        if (parque.main) document.getElementById('main').outerHTML = parque.main;
        if (parque.creditos) document.querySelector('.rodape details p').innerHTML = parque.creditos;
        if (parque.legado) dados.legado = parque.legado;
        if (parque.chaves) dados.chaves = parque.chaves;
        if (parque.dias) {
          const dias = new Map(parque.dias.map(d => [d.data, d]));
          dados.dias = dados.dias.map(d => dias.get(d.data) || d);
        }
      }
      document.querySelectorAll('[data-conta-usj]').forEach(n => {
        n.firstChild.nodeValue = n.dataset.contaUsj;
      });
      document.querySelectorAll('[data-titulo-usj]').forEach(a => {
        const titulo = a.querySelector('strong');
        const trocar = texto => texto.replace(a.dataset.tituloNormal, () => a.dataset.tituloUsj);
        a.title = trocar(a.title);
        titulo.textContent = trocar(titulo.textContent);
      });
      const agenda = document.querySelector('a[href="ingressos.ics"]');
      if (agenda) {
        agenda.href = 'ingressos-universal.ics';
        agenda.download = 'japao-2027-ingressos-universal.ics';
      }
    }

    const seletor = document.querySelector('[data-plano-osaka]');
    if (seletor) {
      const resumo = ativo
        ? 'Em 30/03, o grupo visita o castelo, faz 1h30 de compras em Shinsaibashi e janta em Dotonbori. A Universal ocupa o dia 31. Saem Amerikamura, Den Den Town e Namba Parks.'
        : 'Com a Universal em 31/03, o castelo e o jantar de despedida passam para 30/03. Sobram 1h30 para compras em Shinsaibashi.';
      seletor.innerHTML =
        '<div class="osaka-escolha"><strong id="osaka-titulo">Osaka em 30 e 31/03</strong>' +
        '<div class="osaka-opcoes" role="group" aria-labelledby="osaka-titulo" aria-describedby="osaka-resumo">' +
          '<button type="button" data-plano="padrao" aria-pressed="' + !ativo + '">Castelo e compras</button>' +
          '<button type="button" data-plano="universal" aria-pressed="' + ativo + '">Universal em 31/03</button>' +
        '</div></div>' +
        '<p id="osaka-resumo">' + resumo + '</p>' +
        '<small>A escolha vale neste navegador. ' +
          (geo ? dados.data === '2027-03-30'
            ? '<a href="dia-17.html">Ver 31/03</a>'
            : '<a href="dia-16.html">Ver 30/03</a>' : '') +
          (ativo ? ' <a href="ingressos.html#antes">Ver ingressos</a>' : '') + '</small>';
      seletor.querySelectorAll('button').forEach(botao => {
        botao.addEventListener('click', () => {
          const novo = botao.dataset.plano;
          if (novo === plano) return;
          writeStorage(chave, novo);
          // Um recarregamento local também encerra o mapa e os listeners
          // antigos. A âncora mantém a escolha à vista na lista dos 18 dias.
          const url = new URL(root.location.href);
          url.hash = 'plano-osaka';
          if (local || informado || readStorage(chave) !== novo) {
            url.searchParams.set('osaka', novo);
            root.location.replace(url.href);
          } else {
            root.history.replaceState(root.history.state, '', url.href);
            root.location.reload();
          }
        });
      });
      if (root.location.hash === '#plano-osaka') {
        root.addEventListener('DOMContentLoaded', () => {
          seletor.querySelector('[aria-pressed="true"]').focus({preventScroll: true});
        });
      }
    }

    if (ativo) {
      const alvo = document.querySelector('#numeros .intro, #main .pag-topo');
      if (alvo && !seletor) {
        let texto = 'O roteiro inclui a Universal em 31/03.';
        if (document.getElementById('h-rotas')) texto = 'A visita à Universal ocupa o dia 31/03, a mesma data do passeio a Seul.';
        if (document.getElementById('ingBarra') || document.getElementById('avCompras')) {
          texto = 'O calendário inclui o roteiro com a Universal. Os avisos do app seguem o roteiro sem o parque.';
        }
        alvo.insertAdjacentHTML('afterend', '<p class="osaka-nota">' + texto +
          ' <a href="roteiro.html#plano-osaka">Mudar o roteiro de Osaka</a></p>');
      }
    }

    // Alguns navegadores isolam cada arquivo local ou bloqueiam a gravação.
    // Nesse caso a escolha acompanha os links internos, inclusive os do mapa.
    if (local || informado) {
      function propagar(a) {
        if (!a) return;
        const href = a.getAttribute('href') || '';
        if (!/^(?:dia-\d\d|index|ingressos|roteiro|logistica|preparacao|seul|guias|app|mapa)\.html(?:[?#]|$)/.test(href)) return;
        const link = new URL(href, root.location.href);
        link.searchParams.set('osaka', plano);
        a.setAttribute('href', href.split(/[?#]/)[0] + link.search + link.hash);
      }
      if (dados.dias) dados.dias.forEach(d => {
        if (d.url) d.url += '?osaka=' + plano;
      });
      document.addEventListener('DOMContentLoaded', () => document.querySelectorAll('a[href]').forEach(propagar));
      document.addEventListener('click', ev => propagar(ev.target.closest('a')), true);
    } else {
      const conferir = () => {
        if ((readStorage(chave) === 'universal') !== ativo) root.location.reload();
      };
      root.addEventListener('storage', ev => { if (ev.key === chave || ev.key === null) conferir(); });
      root.addEventListener('pageshow', ev => { if (ev.persisted) conferir(); });
    }
    return ativo;
  }

  function autoInitChrome() {
    bindThemeToggle();
    initMoreDrawer();
    initTopbarActions();
    initPhotoViewer();
  }

  // Sync across browser tabs and OS color-scheme changes
  root.addEventListener('storage', function (ev) {
    if (ev && ev.key === THEME_KEY) {
      var val = ev.newValue === 'light' || ev.newValue === 'dark' ? ev.newValue : 'system';
      applyTheme(val, { persist: false });
    }
  });

  if (systemMedia && typeof systemMedia.addEventListener === 'function') {
    systemMedia.addEventListener('change', function () {
      if (!getStoredTheme()) {
        updateThemeButtons();
        notifyThemeChange(getSystemTheme());
      }
    });
  }

  initPrintDisclosures();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', autoInitChrome);
  } else {
    autoInitChrome();
  }

  root.JP27Shared = {
    programaOsaka: programaOsaka,
    THEME_KEY: THEME_KEY,
    getStoredTheme: getStoredTheme,
    getResolvedTheme: getResolvedTheme,
    applyTheme: applyTheme,
    toggleTheme: toggleTheme,
    updateThemeButtons: updateThemeButtons,
    bindThemeToggle: bindThemeToggle,
    onThemeChange: onThemeChange,
    initPrintDisclosures: initPrintDisclosures,
    initMoreDrawer: initMoreDrawer,
    initTopbarActions: initTopbarActions,
    fotoSrc: fotoSrc,
    imgFoto: imgFoto,
    registerPhoto: registerPhoto,
    initPhotoViewer: initPhotoViewer,
    carregarMapa: carregarMapa,
    attachMapEnhancements: attachMapEnhancements,
    mostrarNoMapa: mostrarNoMapa
  };
})(window);
