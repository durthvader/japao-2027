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

  function autoInitChrome() {
    bindThemeToggle();
    initMoreDrawer();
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
    THEME_KEY: THEME_KEY,
    getStoredTheme: getStoredTheme,
    getResolvedTheme: getResolvedTheme,
    applyTheme: applyTheme,
    toggleTheme: toggleTheme,
    updateThemeButtons: updateThemeButtons,
    bindThemeToggle: bindThemeToggle,
    onThemeChange: onThemeChange,
    initPrintDisclosures: initPrintDisclosures,
    initMoreDrawer: initMoreDrawer
  };
})(window);
