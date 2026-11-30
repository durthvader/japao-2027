'use strict';
(() => {
  if (window.JP27_CONFIG?.provider !== 'cloudflare') return;
  let snapshot = null, csrf = null, pending = null;
  const failure = (message, status = 503) => Object.assign(new Error(message), { status });
  async function http(path, options = {}) {
    let response;
    try { response = await fetch(path, { ...options, credentials: 'same-origin', cache: 'no-store', headers: { Accept: 'application/json', ...options.headers } }); }
    catch { throw failure('Não foi possível conectar às contas. Confira a conexão e tente novamente.'); }
    if (!(response.headers.get('Content-Type') || '').includes('application/json')) throw failure('Entre novamente com seu e-mail para acessar as contas.', 401);
    const value = await response.json();
    if (!response.ok) throw failure(value.error || 'Não foi possível concluir a operação.', response.status);
    if (value.csrf) csrf = value.csrf;
    return value;
  }
  async function read() { snapshot = await http('/api/state'); return snapshot; }
  async function request(path, options = {}) {
    const method = options.method || 'GET';
    if (path === '/api/session') return http('/api/session');
    if (path === '/api/login') { window.location.assign(window.location.pathname); return {}; }
    if (path === '/api/logout') { snapshot = null; csrf = null; window.location.assign('/cdn-cgi/access/logout'); return {}; }
    if (path === '/api/dashboard') return window.jp27Model.dashboard(await read());
    if (path === '/api/export') return { ...window.jp27Model.dashboard(await read()), exported_at: new Date().toISOString(), schema_version: 1 };
    const payload = typeof options.body === 'string' ? JSON.parse(options.body) : options.body || {};
    let action;
    const match = path.match(/^\/api\/(expenses|payments|transfers)(?:\/([^/]+))?$/);
    if (match) {
      const [, entity, encodedId] = match;
      if (encodedId) payload.id = decodeURIComponent(encodedId);
      action = ({ 'POST expenses': 'create_expense', 'PUT expenses': 'update_expense', 'POST payments': 'add_payment',
        'DELETE payments': 'void_payment', 'POST transfers': 'add_transfer', 'PUT transfers': 'update_transfer', 'DELETE transfers': 'void_transfer' })[method + ' ' + entity];
    }
    if (!action) throw failure('Operação não encontrada.', 404);
    if (!snapshot) await read();
    if (!csrf) await http('/api/session');
    const key = JSON.stringify({ action, payload, version: snapshot.version });
    if (pending?.key !== key) pending = { key, id: crypto.randomUUID() };
    const result = await http('/api/mutate', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
      body: JSON.stringify({ action, payload, expected_version: snapshot.version, request_id: pending.id }) });
    snapshot = null; pending = null;
    return result;
  }
  document.addEventListener('click', async event => {
    const link = event.target.closest('a');
    if (link?.getAttribute('href') !== '/api/export') return;
    event.preventDefault();
    try {
      const value = await request('/api/export');
      const url = URL.createObjectURL(new Blob([JSON.stringify(value, null, 2)], { type: 'application/json' }));
      const download = document.createElement('a'); download.href = url; download.download = 'japao-contas-' + value.as_of + '.json'; download.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (cause) { alert(cause.message); }
  }, true);
  window.jp27Cloud = Object.freeze({ request, dashboard: (...args) => window.jp27Model.dashboard(...args) });
})();
