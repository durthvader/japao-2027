'use strict';

(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Fortaleza', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  const money = value => Number.isSafeInteger(value) ? new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(Math.abs(value) / 100) : 'A conferir';
  const signedMoney = value => Number.isSafeInteger(value) ? (value > 0 ? '+ ' : value < 0 ? '- ' : '') + money(value) : 'A conferir';
  const periodMoney = value => Number.isSafeInteger(value) ? (value < 0 ? '- ' : '') + money(value) : 'A conferir';
  const validMonth = value => /^\d{4}-(0[1-9]|1[0-2])$/.test(String(value));
  const monthLabel = (month, year = false) => validMonth(month) ? new Intl.DateTimeFormat('pt-BR', { timeZone: 'UTC', month: 'long', ...(year ? { year: 'numeric' } : {}) }).format(new Date(month + '-01T00:00:00Z')) : 'mês a definir';
  const shortMonth = month => validMonth(month) ? new Intl.DateTimeFormat('pt-BR', { timeZone: 'UTC', month: 'short', year: 'numeric' }).format(new Date(month + '-01T00:00:00Z')).replace('.', '') : 'prazo a definir';
  const dateLabel = (value, withTime = false) => {
    if (!value) return 'Data a confirmar';
    const parsed = new Date(/^\d{4}-\d{2}-\d{2}$/.test(value) ? value + 'T12:00:00-03:00' : value);
    return Number.isNaN(parsed.getTime()) ? 'Data a confirmar' : new Intl.DateTimeFormat('pt-BR', { timeZone: 'America/Fortaleza', day: '2-digit', month: '2-digit', year: 'numeric', ...(withTime ? { hour: '2-digit', minute: '2-digit' } : {}) }).format(parsed);
  };
  const searchText = value => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const sum = values => values.reduce((total, value) => total + value, 0);
  const state = { session: null, data: null, summary: null, page: 'accounts', referenceMonth: '', pixSearch: '', pixMonth: '', purchaseSearch: '', toastTimer: null, loading: null, epoch: 0 };
  const editable = () => ['admin', 'editor'].includes(state.session?.user?.role);
  const familyName = id => (state.data?.families || []).find(f => String(f.id) === String(id))?.name || 'A identificar';
  const expensePayer = expense => expense.declared_payer_family_id || expense.source?.declared_payer_family_id || expense.installment_plan?.payer_family_id || null;
  const tag = (label, color = '') => `<span class="tag ${esc(color)}">${esc(label)}</span>`;
  const empty = (title, text) => `<div class="empty"><h3>${esc(title)}</h3><p>${esc(text)}</p></div>`;
  const newPixButton = () => editable() ? '<button type="button" class="button primary" data-action="new-pix">Registrar Pix</button>' : '';
  const newPurchaseButton = () => editable() ? '<button type="button" class="button primary" data-action="new-purchase">Registrar compra</button>' : '';
  const heading = (title, text, actions = '') => `<div class="page-heading"><div><h1>${esc(title)}</h1>${text ? `<p>${esc(text)}</p>` : ''}</div>${actions ? `<div class="heading-actions">${actions}</div>` : ''}</div>`;

  function notify(message) {
    clearTimeout(state.toastTimer);
    $('#toast').textContent = message; $('#toast').hidden = false;
    state.toastTimer = setTimeout(() => { $('#toast').hidden = true; }, 5500);
  }
  function clearPrivateState() {
    state.epoch++; state.loading = null;
    state.data = null; state.summary = null; state.referenceMonth = '';
    state.pixSearch = ''; state.pixMonth = ''; state.purchaseSearch = '';
    $('#page-content').innerHTML = '';
    $('#user-name').textContent = ''; $('#user-avatar').textContent = ''; $('#updated-at').textContent = '';
    $('#account-menu').removeAttribute('open'); $('#modal').close(); $('#modal-content').innerHTML = '';
  }
  function showGate(kind, message = '') {
    $('#app').hidden = true; $('#gate').hidden = false; $('.skip-link').setAttribute('href', '#main');
    const usesAccess = window.JP27_CONFIG?.provider === 'cloudflare';
    $('#login-form').hidden = kind !== 'login' || usesAccess; $('#gate-status').hidden = kind === 'login';
    $('#access-login').hidden = kind !== 'login' || !usesAccess;
    $('#access-error').textContent = usesAccess ? message : ''; $('#access-error').hidden = !usesAccess || !message;
    $('#password').value = ''; $('#login-error').textContent = message; $('#login-error').hidden = !message;
    if (kind === 'offline') $('#gate-status').innerHTML = `<span class="eyebrow">ÁREA PRIVADA</span><h2>Não foi possível abrir as contas</h2><p>${esc(message || 'Confira a conexão e tente novamente.')}</p><button type="button" class="button primary" data-action="retry">Tentar novamente</button>`;
  }
  async function api(path, options = {}) {
    try {
      if (window.jp27Cloud && (window.JP27_CONFIG?.supabaseUrl || window.JP27_CONFIG?.provider === 'cloudflare')) return await window.jp27Cloud.request(path, options);
      const headers = { Accept: 'application/json', ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.method && options.method !== 'GET' && state.session?.csrf ? { 'X-CSRF-Token': state.session.csrf } : {}), ...(options.headers || {}) };
      const response = await fetch(path, { ...options, headers, credentials: 'same-origin', cache: 'no-store' });
      if (!(response.headers.get('content-type') || '').includes('application/json')) throw Object.assign(new Error('O serviço privado das contas não respondeu. Tente novamente.'), { status: response.status });
      const payload = await response.json();
      if (!response.ok) throw Object.assign(new Error(payload.error || payload.message || 'Não foi possível concluir a operação.'), { status: response.status });
      return payload;
    } catch (cause) {
      if ([401, 403].includes(cause.status)) {
        const hadSession = Boolean(state.session); state.session = null; clearPrivateState();
        showGate('login', cause.status === 403 ? cause.message : hadSession ? 'Sua sessão terminou. Entre novamente.' : '');
      }
      throw cause;
    }
  }
  function buildSummary() {
    const current = state.data.as_of.slice(0, 7);
    const initial = window.jp27CreditorSummary.build(state.data);
    const last = initial.last_month > current ? initial.last_month : current;
    if (!validMonth(state.referenceMonth) || state.referenceMonth < current || state.referenceMonth > last) state.referenceMonth = current;
    state.summary = state.referenceMonth === current ? initial : window.jp27CreditorSummary.build(state.data, { month: state.referenceMonth });
  }
  async function loadDashboard() {
    if (state.loading) return state.loading;
    const epoch = state.epoch;
    const loading = (async () => {
      const dashboard = await api('/api/dashboard');
      if (epoch !== state.epoch || !state.session?.user) return;
      state.data = dashboard; buildSummary();
      $('#gate').hidden = true; $('#app').hidden = false; $('.skip-link').setAttribute('href', '#dashboard');
      const user = state.session?.user || {};
      $('#user-name').textContent = user.username || user.email || 'Acesso da família';
      $('#user-avatar').textContent = ($('#user-name').textContent[0] || 'F').toUpperCase();
      $('#user-role').textContent = editable() ? 'Pode registrar pagamentos' : 'Acesso de consulta';
      $('#updated-at').textContent = `Posição em ${dateLabel(state.data.as_of)}`; render();
    })();
    state.loading = loading;
    try { await loading; } finally { if (state.loading === loading) state.loading = null; }
  }
  const forms = window.jp27Forms?.setup({ getData: () => state.data, getSession: () => state.session, request: api, onSaved: loadDashboard, notify });

  function warnings() {
    return state.summary.warnings?.length ? `<div class="notice warning" role="status"><div class="notice-text"><strong>Há valores para conferir.</strong><ul>${state.summary.warnings.map(message => `<li>${esc(message)}</li>`).join('')}</ul><button type="button" class="text-link" data-page="purchases">Consultar compras</button></div></div>` : '';
  }
  function rowAmount(value, row, signed = false, known = false) {
    if (!Number.isSafeInteger(value) || (!known && row.partial && value === 0)) return '<span class="subtle">A conferir</span>';
    return esc(signed ? signedMoney(value) : periodMoney(value));
  }
  function remainingLabel(summary) {
    if (summary.remaining_start_month > summary.last_month) return 'Meses<br>restantes';
    if (summary.remaining_start_month === summary.last_month) return esc(monthLabel(summary.last_month));
    const sameYear = summary.remaining_start_month.slice(0, 4) === summary.last_month.slice(0, 4);
    return esc(monthLabel(summary.remaining_start_month, !sameYear)) + '<br>a ' + esc(monthLabel(summary.last_month, !sameYear));
  }
  function creditorTable(creditor) {
    const summary = state.summary;
    return `<section class="panel creditor-panel" aria-labelledby="creditor-${esc(creditor.family_id)}"><div class="creditor-topline"><h2 id="creditor-${esc(creditor.family_id)}">${esc(creditor.name)}</h2>${creditor.partial ? tag('Valores parciais', 'amber') : ''}</div><div class="table-scroll creditor-scroll" tabindex="0" role="region" aria-label="Contas de ${esc(creditor.name)}"><table class="creditor-table"><caption class="sr-only">Saldo de ${esc(creditor.name)} com cada família. Positivo significa a receber; negativo, a pagar. Os três períodos somam o saldo.</caption><thead><tr><th scope="col">Com quem</th><th scope="col" class="summary-col">Valor total<br>da cota</th><th scope="col" class="summary-col">Já pagou<br>a ${esc(creditor.name)}</th><th scope="col" class="summary-col balance-col">Saldo de ${esc(creditor.name)}<br>até ${esc(shortMonth(summary.last_month))}</th><th class="operator-col" aria-hidden="true"></th><th scope="col" class="period-col">A pagar em<br>${esc(monthLabel(summary.month))}</th><th class="operator-col period-operator" aria-hidden="true">+</th><th scope="col" class="period-col">A pagar em<br>${esc(monthLabel(summary.next_month))}</th><th class="operator-col period-operator" aria-hidden="true">+</th><th scope="col" class="period-col">${remainingLabel(summary)}</th></tr></thead><tbody>${creditor.rows.map(row => `<tr><th scope="row">${esc(row.name)}${row.partial ? `<span class="table-label">${tag('Parcial', 'amber')}</span>` : ''}</th><td class="summary-col amount">${rowAmount(row.gross_cents, row)}</td><td class="summary-col amount">${rowAmount(row.paid_cents, row, false, true)}</td><td class="summary-col amount balance-col ${row.balance_cents < 0 ? 'balance-negative' : row.balance_cents > 0 ? 'balance-positive' : 'balance-zero'}">${rowAmount(row.balance_cents, row, true)}</td><td class="operator-col" aria-hidden="true">=</td><td class="period-col amount">${rowAmount(row.current_cents, row)}</td><td class="operator-col period-operator" aria-hidden="true">+</td><td class="period-col amount">${rowAmount(row.next_cents, row)}</td><td class="operator-col period-operator" aria-hidden="true">+</td><td class="period-col amount">${rowAmount(row.remaining_cents, row)}</td></tr>`).join('')}</tbody></table></div><p class="scroll-hint">Deslize a tabela para consultar os próximos meses.</p>${creditor.rows.some(row => row.unscheduled_cents) ? '<p class="summary-note">Há valores sem mês definido no saldo. Confira os calendários em Compras.</p>' : ''}${creditor.rows.some(row => row.credit_only) ? '<p class="summary-note">Há um adiantamento para compras futuras. Esse valor permanece como crédito da família que enviou.</p>' : ''}</section>`;
  }
  function bilateralDetails() {
    const pairs = [], seen = new Set();
    for (const owner of state.summary.creditors) for (const row of owner.rows) {
      if (!row.bilateral) continue;
      const key = [owner.family_id, row.family_id].sort().join('|');
      if (seen.has(key) || row.balance_cents < 0) continue;
      seen.add(key); pairs.push({ owner, row });
    }
    if (!pairs.length) return '';
    return `<details class="disclosure"><summary>Como foi feito o encontro de contas</summary><div>${pairs.map(({ owner, row }) => `<section class="detail-section"><h3>${esc(row.name)} e ${esc(owner.name)}</h3><p class="form-help">As cotas completas das compras cadastradas e os Pix dos dois entram no acerto de ${esc(monthLabel(state.summary.month))}.</p><div class="table-scroll"><table><tbody><tr><td>Cota de ${esc(row.name)} nas compras de ${esc(owner.name)}</td><td class="amount">${money(row.gross_cents)}</td></tr><tr><td>Menos os Pix de ${esc(row.name)} para ${esc(owner.name)}</td><td class="amount">- ${money(row.paid_cents)}</td></tr><tr><td>Menos a cota de ${esc(owner.name)} nas compras de ${esc(row.name)}</td><td class="amount">- ${money(row.reverse_gross_cents)}</td></tr>${row.sent_cents ? `<tr><td>Mais os Pix de ${esc(owner.name)} para ${esc(row.name)}</td><td class="amount">+ ${money(row.sent_cents)}</td></tr>` : ''}<tr><th scope="row">Saldo de ${esc(owner.name)} com ${esc(row.name)}</th><td class="amount"><strong>${signedMoney(row.balance_cents)}</strong></td></tr></tbody></table></div></section>`).join('')}</div></details>`;
  }
  function renderAccounts() {
    const summary = state.summary, current = state.data.as_of.slice(0, 7);
    const maxMonth = summary.last_month > current ? summary.last_month : current;
    return heading('Contas entre as famílias', 'Os saldos pertencem à pessoa indicada no título de cada quadro.', newPixButton()) + warnings() + `<div class="mini-legend"><span><strong>+ Positivo:</strong> a receber</span><span><strong>- Negativo:</strong> a pagar</span><span>Os períodos somam o saldo até ${esc(shortMonth(summary.last_month))}.</span></div><div class="period-controls"><div><label for="reference-month">Mês do acerto</label><input id="reference-month" type="month" min="${current}" max="${maxMonth}" value="${summary.month}"></div>${summary.month !== current ? '<button type="button" class="button" data-action="current-month">Voltar ao mês atual</button>' : ''}<button type="button" class="button quiet" data-action="refresh">Atualizar registros</button></div>${summary.month !== current ? `<p class="summary-note">Planejamento de ${esc(monthLabel(summary.month, true))} com os Pix registrados até ${esc(dateLabel(summary.as_of))}.</p>` : ''}${summary.creditors.length ? summary.creditors.map(creditorTable).join('') + bilateralDetails() : `<section class="panel creditor-panel">${empty('Nenhuma compra cadastrada', 'As contas aparecem quando uma família registra uma compra e suas cotas.')}${newPurchaseButton()}</section>`}`;
  }

  function transferRows(transfers) {
    return transfers.map(transfer => `<tr><td class="pix-date">${esc(dateLabel(transfer.paid_on))}</td><td>${esc(transfer.from_name || transfer.from || familyName(transfer.from_id))}</td><td>${esc(transfer.to_name || transfer.to || familyName(transfer.to_id))}</td><td class="amount">${money(transfer.amount_cents)}</td><td><button type="button" class="button small" data-action="pix-detail" data-id="${esc(transfer.id)}">Ver Pix</button></td></tr>`).join('');
  }
  function pixResults() {
    const query = searchText(state.pixSearch);
    const matches = transfer => !query || searchText([transfer.from_name, transfer.to_name, transfer.from, transfer.to, transfer.notes, dateLabel(transfer.paid_on), money(transfer.amount_cents)].join(' ')).includes(query);
    const months = state.summary.transfers_by_month.filter(group => !state.pixMonth || group.month === state.pixMonth).map(group => ({ ...group, transfers: group.transfers.filter(matches) })).filter(group => group.transfers.length);
    const undated = state.pixMonth ? [] : state.summary.undated_transfers.filter(matches);
    if (!months.length && !undated.length) return empty('Nenhum Pix encontrado', 'Confira o mês ou o nome pesquisado.');
    const total = sum(months.flatMap(group => group.transfers).map(t => t.amount_cents)) + sum(undated.map(t => t.amount_cents));
    return `<div class="table-scroll"><table class="pix-table"><thead><tr><th scope="col">Data</th><th scope="col">Quem pagou</th><th scope="col">Quem recebeu</th><th scope="col">Valor</th><th scope="col">Registro</th></tr></thead><tbody>${months.map(group => `<tr class="pix-month-row"><th scope="rowgroup" colspan="5">${esc(monthLabel(group.month, true))}</th></tr>${transferRows(group.transfers)}<tr class="pix-subtotal"><th scope="row" colspan="3">${query ? 'Subtotal exibido' : 'Subtotal do mês'}</th><td class="amount">${money(sum(group.transfers.map(t => t.amount_cents)))}</td><td></td></tr>`).join('')}${undated.length ? `<tr class="pix-month-row"><th scope="rowgroup" colspan="5">Data a confirmar</th></tr>${transferRows(undated)}<tr class="pix-subtotal"><th scope="row" colspan="3">Subtotal sem data</th><td class="amount">${money(sum(undated.map(t => t.amount_cents)))}</td><td></td></tr>` : ''}<tr class="pix-grand-total"><th scope="row" colspan="3">${state.pixMonth || query ? 'Total exibido' : 'Total geral'}</th><td class="amount">${money(total)}</td><td></td></tr></tbody></table></div>`;
  }
  function renderPix() {
    return heading('Pix mês a mês', 'Cada linha mostra uma transferência registrada.', newPixButton()) + `<section class="panel"><div class="filters"><label class="sr-only" for="pix-search">Pesquisar Pix</label><input id="pix-search" type="search" placeholder="Pesquisar por nome ou observação" value="${esc(state.pixSearch)}"><label class="sr-only" for="pix-month">Mês dos Pix</label><select id="pix-month"><option value="">Todos os meses</option>${state.summary.transfers_by_month.map(group => `<option value="${group.month}"${state.pixMonth === group.month ? ' selected' : ''}>${esc(monthLabel(group.month, true))}</option>`).join('')}</select></div><div id="pix-results">${pixResults()}</div></section>`;
  }
  function calendarLabel(expense) {
    const plan = expense.installment_plan;
    if (plan) {
      const months = (plan.items || []).map(item => item.due_on?.slice(0, 7) || item.due_month).filter(validMonth).sort();
      return `${Number(plan.count)} ${Number(plan.count) === 1 ? 'parcela' : 'parcelas'}${months.length ? ` · ${shortMonth(months[0])}${months.at(-1) !== months[0] ? ' a ' + shortMonth(months.at(-1)) : ''}` : ' · meses a confirmar'}`;
    }
    return expense.due_on ? dateLabel(expense.due_on) : expense.payment_status === 'paid' ? 'Pago ao fornecedor' : 'Prazo a confirmar';
  }
  function purchaseResults() {
    const query = searchText(state.purchaseSearch);
    const expenses = (state.data.expenses || []).filter(expense => !query || searchText([expense.title, expense.category, familyName(expensePayer(expense))].join(' ')).includes(query));
    if (!expenses.length) return empty('Nenhuma compra encontrada', 'As compras e reservas registradas aparecerão aqui.');
    return `<div class="table-scroll"><table class="purchase-table"><thead><tr><th scope="col">Compra ou reserva</th><th scope="col">Responsável</th><th scope="col">Valor total</th><th scope="col">Calendário</th><th scope="col">Registro</th></tr></thead><tbody>${expenses.map(expense => `<tr><td><span class="table-title">${esc(expense.title)}</span><span class="cell-meta">${esc(expense.category || 'Outros')}${expense.status === 'cancelled' ? ' · cancelada' : ''}</span>${expense.verified !== true ? tag('Em conferência', 'amber') : ''}</td><td>${esc(familyName(expensePayer(expense)))}</td><td class="amount">${money(expense.total_cents)}</td><td>${esc(calendarLabel(expense))}</td><td><button type="button" class="button small" data-action="purchase-detail" data-id="${esc(expense.id)}">Ver compra</button></td></tr>`).join('')}</tbody></table></div>`;
  }
  function renderPurchases() {
    return heading('Compras e reservas', 'Valores, responsáveis e cotas das famílias.', newPurchaseButton()) + `<section class="panel"><div class="filters"><label class="sr-only" for="purchase-search">Pesquisar compras</label><input id="purchase-search" type="search" placeholder="Pesquisar compra ou responsável" value="${esc(state.purchaseSearch)}"></div><div id="purchase-results">${purchaseResults()}</div></section>`;
  }
  function renderHistory() {
    const items = [...(state.data.audit || [])].sort((a, b) => String(b.at || '').localeCompare(String(a.at || '')));
    return heading('Histórico de alterações', 'Compras e pagamentos mantêm o registro de suas alterações.') + `<section class="panel">${items.length ? items.map(item => `<article class="audit-entry"><strong>${esc(item.description || item.action || 'Registro atualizado')}</strong><p>${esc(item.actor || 'Grupo')} · ${esc(dateLabel(item.at, true))}</p></article>`).join('') : empty('O histórico começa aqui', 'As alterações feitas pelas famílias aparecerão nesta página.')}</section>`;
  }
  function render() {
    if (!state.data || !state.summary) return;
    $$('[data-page]').forEach(button => { const active = button.dataset.page === state.page; button.classList.toggle('active', active); if (active) button.setAttribute('aria-current', 'page'); else button.removeAttribute('aria-current'); });
    const renderers = { accounts: renderAccounts, pix: renderPix, purchases: renderPurchases, history: renderHistory };
    $('#page-content').innerHTML = (renderers[state.page] || renderAccounts)();
  }
  function setPage(page) {
    if (!['accounts', 'pix', 'purchases', 'history'].includes(page) || !state.data) return;
    state.page = page; $('#account-menu').removeAttribute('open'); render(); window.scrollTo({ top: 0, behavior: 'instant' });
  }
  async function logout() {
    try { await api('/api/logout', { method: 'POST', body: '{}' }); }
    catch (cause) { if (![401, 403].includes(cause.status)) return notify(cause.message || 'Não foi possível sair. Tente novamente.'); }
    state.session = null; state.page = 'accounts'; clearPrivateState(); showGate('login');
  }
  async function init() {
    if (window.JP27_CONFIG?.supabaseUrl) {
      $('#username').type = 'email'; $('#username').inputMode = 'email'; $('label[for="username"]').textContent = 'E-mail de acesso';
      $$('[data-action="change-password"]').forEach(button => { button.hidden = false; });
    }
    try {
      if (!window.jp27CreditorSummary?.build || !window.jp27Forms?.setup) throw new Error('Recarregue a página para carregar as contas.');
      state.session = await api('/api/session');
      if (!state.session?.user) { state.session = null; return showGate('login'); }
      await loadDashboard();
    } catch (cause) { if (![401, 403].includes(cause.status)) showGate('offline', cause.message || 'Confira a conexão e tente novamente.'); }
  }
  document.addEventListener('click', event => {
    if (!event.target.closest('#account-menu')) $('#account-menu').removeAttribute('open');
    const target = event.target.closest('[data-page], [data-action]'); if (!target) return;
    if (target.dataset.page) return setPage(target.dataset.page);
    const action = target.dataset.action; $('#account-menu').removeAttribute('open');
    if (action === 'new-pix' && editable()) forms.transfer({ from: state.session?.user?.family_id || '' });
    else if (action === 'pix-detail') forms.transferDetail(target.dataset.id);
    else if (action === 'new-purchase' && editable()) forms.expense();
    else if (action === 'purchase-detail') forms.expenseDetail(target.dataset.id);
    else if (action === 'change-password' && state.session) forms.password();
    else if (action === 'current-month') { state.referenceMonth = state.data.as_of.slice(0, 7); buildSummary(); render(); }
    else if (action === 'refresh') loadDashboard().then(() => notify('Registros atualizados.')).catch(cause => { if (![401, 403].includes(cause.status)) notify(cause.message || 'Não foi possível atualizar.'); });
    else if (action === 'retry') init();
  });
  document.addEventListener('change', event => {
    if (event.target.id === 'reference-month') {
      const value = event.target.value;
      if (!validMonth(value) || value < event.target.min || value > event.target.max) { event.target.value = state.summary.month; return notify('Escolha um mês dentro do período da viagem.'); }
      state.referenceMonth = value; buildSummary(); render(); $('#reference-month')?.focus({ preventScroll: true });
    }
    if (event.target.id === 'pix-month') { state.pixMonth = event.target.value; $('#pix-results').innerHTML = pixResults(); }
  });
  document.addEventListener('input', event => {
    if (event.target.id === 'pix-search') { state.pixSearch = event.target.value; $('#pix-results').innerHTML = pixResults(); }
    if (event.target.id === 'purchase-search') { state.purchaseSearch = event.target.value; $('#purchase-results').innerHTML = purchaseResults(); }
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && $('#account-menu').open) { $('#account-menu').removeAttribute('open'); $('#account-menu > summary').focus(); } });
  $('#login-form').addEventListener('submit', async event => {
    event.preventDefault(); const form = event.target, button = $('button[type="submit"]', form);
    if (!form.reportValidity()) return;
    button.disabled = true; $('#login-error').hidden = true;
    try {
      await api('/api/login', { method: 'POST', body: JSON.stringify({ username: $('#username').value.trim(), password: $('#password').value }) });
      $('#password').value = ''; state.session = await api('/api/session'); state.page = 'accounts'; state.referenceMonth = ''; await loadDashboard();
    } catch (cause) { $('#login-error').textContent = cause.message || 'Não foi possível entrar. Tente novamente.'; $('#login-error').hidden = false; $('#password').value = ''; }
    finally { button.disabled = false; }
  });
  $('#logout').addEventListener('click', logout);
  function checkCalendar() {
    if (state.session && state.data && state.data.as_of !== today() && !document.hidden) loadDashboard().catch(cause => { if (![401, 403].includes(cause.status)) notify('Atualize os registros para consultar o mês atual.'); });
  }
  setInterval(checkCalendar, 60000); window.addEventListener('focus', checkCalendar); document.addEventListener('visibilitychange', checkCalendar);
  init();
})();
