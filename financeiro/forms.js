'use strict';

// Authenticated forms share the same API as the cloud and local ledgers.
(() => {
  const esc = value => String(value ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Fortaleza', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  const money = value => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(Number(value || 0) / 100);
  const amount = value => Number.isSafeInteger(value) ? (value / 100).toFixed(2).replace('.', ',') : '';
  const parse = value => {
    const text = String(value ?? '').trim().replace(/\s/g, '').replace(/^R\$/, '');
    const normalized = text.includes(',') ? text.replace(/\./g, '').replace(',', '.') : text;
    if (!/^\d+(?:\.\d{1,2})?$/.test(normalized)) return NaN;
    const [whole, fraction = ''] = normalized.split('.');
    const result = Number(whole) * 100 + Number(fraction.padEnd(2, '0'));
    return Number.isSafeInteger(result) ? result : NaN;
  };
  const validDay = value => /^\d{4}-\d{2}-\d{2}$/.test(value) && !Number.isNaN(Date.parse(value + 'T00:00:00Z')) && new Date(value + 'T00:00:00Z').toISOString().slice(0, 10) === value;
  const validMonth = value => /^\d{4}-(0[1-9]|1[0-2])$/.test(value);
  const date = value => value ? new Intl.DateTimeFormat('pt-BR', { timeZone: 'UTC' }).format(new Date(value + 'T00:00:00Z')) : 'Data a confirmar';
  const monthName = value => validMonth(value) ? new Intl.DateTimeFormat('pt-BR', { timeZone: 'UTC', month: 'long', year: 'numeric' }).format(new Date(value + '-01T00:00:00Z')) : 'Mês a confirmar';
  const clone = value => value == null ? value : JSON.parse(JSON.stringify(value));
  const payer = expense => expense?.declared_payer_family_id || expense?.source?.declared_payer_family_id || expense?.installment_plan?.payer_family_id || '';
  const isComposite = expense => expense?.source?.card_schedule_type === 'multiple_purchases';
  const selected = (a, b) => String(a ?? '') === String(b ?? '') ? ' selected' : '';

  function setup({ getData, getSession, request, onSaved, notify = () => {} }) {
    const dialog = document.querySelector('#modal');
    const content = document.querySelector('#modal-content');
    if (!dialog || !content) throw new Error('A janela de registros não está disponível.');
    const $ = selector => content.querySelector(selector);
    const $$ = selector => [...content.querySelectorAll(selector)];
    const data = () => getData() || {};
    const families = () => data().families || [];
    const familyName = id => families().find(f => String(f.id) === String(id))?.name || 'Família a identificar';
    const editable = () => ['admin', 'editor'].includes(getSession()?.user?.role);
    const findExpense = id => (data().expenses || []).find(e => String(e.id) === String(id));
    const findTransfer = id => (data().transfers || []).find(t => String(t.id) === String(id));
    const familyOptions = value => families().map(f => `<option value="${esc(f.id)}"${selected(value, f.id)}>${esc(f.name)}</option>`).join('');
    const closeButton = '<button type="button" class="button" data-form-action="close">Fechar</button>';
    const cancelButton = '<button type="button" class="button" data-form-action="close">Cancelar</button>';
    let active = null;
    let busy = false;

    function close() { if (!busy) dialog.close(); }
    function open(title, body, { form = '', actions = closeButton, eyebrow = 'CONTAS DA VIAGEM' } = {}) {
      if (busy) return;
      content.innerHTML = `${form ? `<form id="${esc(form)}">` : ''}<div class="modal-header"><div><span class="eyebrow">${esc(eyebrow)}</span><h2 id="modal-title">${esc(title)}</h2></div><button class="modal-close" type="button" data-form-action="close" aria-label="Fechar janela">×</button></div><div class="modal-body"><p id="modal-error" class="form-error" role="alert" hidden></p>${body}</div><div class="modal-actions">${actions}</div>${form ? '</form>' : ''}`;
      if (!dialog.open) dialog.showModal();
    }
    function error(message) {
      const node = $('#modal-error');
      if (!node) return notify(message);
      node.textContent = message;
      node.hidden = false;
      $('.modal-body')?.scrollTo({ top: 0 });
      node.focus?.();
    }
    const field = (label, html, full = false) => `<div class="field${full ? ' full' : ''}">${label}${html}</div>`;
    const detailRow = (label, value) => `<div class="detail-row"><span>${esc(label)}</span><strong>${value}</strong></div>`;
    const receipt = (id, label = 'Abrir comprovante') => id ? `<a class="button small" href="/api/receipts/${encodeURIComponent(id)}">${esc(label)}</a>` : '';

    function transfer(defaults = {}) {
      if (!editable()) return;
      if (typeof defaults === 'string') defaults = { id: defaults };
      const existing = defaults.id ? findTransfer(defaults.id) : null;
      if (defaults.id && (!existing || existing.voided_at)) return notify('Este pagamento não pode ser editado.');
      active = { type: 'transfer', original: clone(existing) };
      const from = existing?.from_id ?? defaults.from_id ?? defaults.from ?? '';
      const to = existing?.to_id ?? defaults.to_id ?? defaults.to ?? '';
      const cents = existing?.amount_cents ?? defaults.amount_cents ?? defaults.amount;
      const unknown = Boolean(existing && !existing.paid_on);
      const body = `<div class="form-grid">${field('<label for="transfer-from">Quem pagou?</label>', `<select id="transfer-from" name="from_id" required><option value="">Selecionar</option>${familyOptions(from)}</select>`)}${field('<label for="transfer-to">Quem recebeu?</label>', `<select id="transfer-to" name="to_id" required><option value="">Selecionar</option>${familyOptions(to)}</select>`)}${field('<label for="transfer-amount">Valor do Pix (R$)</label>', `<input id="transfer-amount" name="amount" inputmode="decimal" required placeholder="0,00" value="${esc(amount(cents))}">`)}${field('<label for="transfer-date">Data do Pix</label>', `<input id="transfer-date" name="paid_on" type="date" max="${today()}" value="${esc(existing ? existing.paid_on || '' : today())}"${unknown ? ' disabled' : ' required'}>`)}${unknown ? field('', '<label><input type="checkbox" name="date_unknown" id="transfer-date-unknown" checked> Data a confirmar</label>', true) : ''}${field('<label for="transfer-notes">Observação <small>opcional</small></label>', `<textarea id="transfer-notes" name="notes" maxlength="5000">${esc(existing?.notes || '')}</textarea>`, true)}</div>`;
      open(existing ? 'Editar Pix' : 'Registrar Pix', body, { form: 'transfer-form', actions: cancelButton + '<button type="submit" class="button primary">Salvar Pix</button>', eyebrow: 'PAGAMENTO ENTRE FAMÍLIAS' });
    }

    function transferDetail(id) {
      const transfer = findTransfer(id);
      if (!transfer) return;
      active = { type: 'transfer-detail', original: clone(transfer) };
      open('Detalhes do Pix', detailRow('Quem pagou', esc(familyName(transfer.from_id))) + detailRow('Quem recebeu', esc(familyName(transfer.to_id))) + detailRow('Valor', money(transfer.amount_cents)) + detailRow('Data', esc(date(transfer.paid_on))) + (transfer.notes ? `<p class="detail-notes">${esc(transfer.notes).replace(/\n/g, '<br>')}</p>` : '') + (transfer.voided_at ? detailRow('Situação', 'Anulado') + (transfer.voided_reason ? `<p class="detail-notes">${esc(transfer.voided_reason)}</p>` : '') : '') + receipt(transfer.receipt_id), { actions: closeButton + (editable() && !transfer.voided_at ? `<button type="button" class="button" data-form-action="edit-transfer" data-id="${esc(id)}">Editar</button><button type="button" class="button danger" data-form-action="void-transfer" data-id="${esc(id)}">Anular Pix</button>` : '') });
    }

    function allocationRows(allocations) {
      return families().map((family, index) => `<label class="allocation-row" for="allocation-${index}"><span>${esc(family.name)}</span><input id="allocation-${index}" class="allocation-input" data-family="${esc(family.id)}" inputmode="decimal" required aria-label="Cota de ${esc(family.name)}" value="${amount(allocations.find(a => String(a.family_id) === String(family.id))?.amount_cents || 0)}"></label>`).join('');
    }
    function installmentRows(items) {
      $('#installment-rows').innerHTML = items.length ? `<table><thead><tr><th>Parcela</th><th>Valor (R$)</th><th>Mês</th><th>Dia <small>opcional</small></th></tr></thead><tbody>${items.map((item, index) => `<tr class="installment-row" data-number="${index + 1}"><td>${index + 1}/${items.length}</td><td><input class="installment-amount" aria-label="Valor da parcela ${index + 1}" inputmode="decimal" value="${amount(item.amount_cents)}" required></td><td><input class="installment-month" aria-label="Mês da parcela ${index + 1}" type="month" value="${esc(item.due_month || item.due_on?.slice(0, 7) || '')}"></td><td><input class="installment-due" aria-label="Dia da parcela ${index + 1}" type="date" value="${esc(item.due_on || '')}"></td></tr>`).join('')}</tbody></table>` : '';
      updateSums();
      syncScheduleMode();
    }
    function installmentItems() {
      return $$('.installment-row').map((row, index) => {
        const previous = active?.original?.installment_plan?.items?.[index] || {};
        const due = row.querySelector('.installment-due').value || null;
        const month = row.querySelector('.installment-month').value || due?.slice(0, 7) || null;
        const cents = parse(row.querySelector('.installment-amount').value);
        const previousMonth = previous.due_month || previous.due_on?.slice(0, 7) || null;
        const unchanged = !active?.resetInstallmentPayments && previous.number === index + 1 &&
          previous.amount_cents === cents && previousMonth === month && (previous.due_on || null) === due &&
          active?.original?.installment_plan?.kind === $('#installment-kind')?.value;
        return { ...clone(previous), number: index + 1, amount_cents: cents, due_on: due, due_month: month,
          paid_on: unchanged ? previous.paid_on || null : null,
          payment_state: unchanged ? previous.payment_state || (previous.paid_on ? 'paid' : 'unknown') : 'unknown' };
      });
    }
    function syncScheduleMode() {
      const supplier = $('#installment-kind')?.value === 'supplier';
      if ($('#supplier-settings')) $('#supplier-settings').hidden = !supplier;
      if ($('#installment-settings')) {
        $('#installment-settings').hidden = supplier;
        $$('#installment-settings input, #installment-settings select, #installment-settings button').forEach(control => { control.disabled = supplier; });
      }
    }
    function splitEqual() {
      const total = parse($('#expense-total')?.value);
      const inputs = $$('.allocation-input');
      if (!Number.isSafeInteger(total) || total <= 0 || !inputs.length) return error('Informe o valor total para dividir as cotas.');
      const ordered = [...inputs].sort((a, b) => a.dataset.family.localeCompare(b.dataset.family));
      ordered.forEach((input, index) => { input.value = amount(Math.floor(total / ordered.length) + (index < total % ordered.length ? 1 : 0)); });
      updateSums();
    }
    function updateSums() {
      const total = parse($('#expense-total')?.value);
      const allocations = $$('.allocation-input').map(input => parse(input.value));
      const allocationSum = allocations.reduce((sum, value) => sum + (Number.isSafeInteger(value) ? value : 0), 0);
      if ($('#allocation-total')) $('#allocation-total').textContent = `Soma das cotas: ${money(allocationSum)}${Number.isSafeInteger(total) ? allocationSum === total ? ' · confere com o total' : ' · diferença de ' + money(Math.abs(total - allocationSum)) : ''}`;
      const items = $$('.installment-amount').map(input => parse(input.value));
      const installmentSum = items.reduce((sum, value) => sum + (Number.isSafeInteger(value) ? value : 0), 0);
      if ($('#installment-total')) $('#installment-total').textContent = items.length ? `Soma das parcelas: ${money(installmentSum)}${Number.isSafeInteger(total) ? installmentSum === total ? ' · confere com o total' : ' · diferença de ' + money(Math.abs(total - installmentSum)) : ''}` : '';
    }
    function generateInstallments() {
      const total = parse($('#expense-total')?.value);
      const count = Number($('#installment-count')?.value);
      const kind = $('#installment-kind')?.value;
      if (isComposite(active?.original) && kind !== 'family_reimbursement') return error('As faturas desta compra têm valores próprios. Edite os valores cadastrados ou selecione o acordo de parcelas entre famílias.');
      if (!Number.isSafeInteger(total) || total <= 0) return error('Informe o valor da compra para gerar as parcelas.');
      if (!Number.isInteger(count) || count < 1 || count > 36 || total < count) return error('Informe de 1 a 36 parcelas, cada uma com pelo menos R$ 0,01.');
      const firstMonth = $('#installment-first-month')?.value;
      if (!validMonth(firstMonth)) return error('Informe o primeiro mês das parcelas.');
      const [year, month] = firstMonth.split('-').map(Number);
      const previous = installmentItems();
      active.resetInstallmentPayments = true;
      installmentRows(Array.from({ length: count }, (_, index) => ({ amount_cents: Math.floor(total / count) + (index < total % count ? 1 : 0), due_month: new Date(Date.UTC(year, month - 1 + index, 1)).toISOString().slice(0, 7), due_on: previous[index]?.due_on?.slice(0, 7) === new Date(Date.UTC(year, month - 1 + index, 1)).toISOString().slice(0, 7) ? previous[index].due_on : null })));
    }

    function expense(id) {
      if (!editable()) return;
      const original = id ? findExpense(id) : null;
      if (id && !original) return notify('Compra não encontrada.');
      active = { type: 'expense', original: clone(original) };
      const pricing = { ...original?.source?.pricing, ...original?.pricing };
      const plan = original?.installment_plan;
      const mode = plan ? plan.kind : 'supplier';
      const originalReference = original?.original_amount ? String(original.original_amount).replace('.', ',') : '';
      const options = (values, value) => values.map(([key, label]) => `<option value="${key}"${selected(value, key)}>${label}</option>`).join('');
      const body = `<div class="form-grid">${field('<label for="expense-title">Compra ou reserva</label>', `<input id="expense-title" name="title" required maxlength="200" value="${esc(original?.title || '')}">`, true)}${field('<label for="expense-total">Valor total em reais (R$)</label>', `<input id="expense-total" name="total" inputmode="decimal" required placeholder="0,00" value="${amount(original?.total_cents)}">`)}${field('<label for="expense-payer">Quem assumiu a compra?</label>', `<select id="expense-payer" name="declared_payer_family_id" required><option value="">Selecionar</option>${familyOptions(payer(original))}</select>`)}${field('<label for="expense-category">Categoria</label>', `<input id="expense-category" name="category" required maxlength="80" list="expense-categories" value="${esc(original?.category || 'Outros')}"><datalist id="expense-categories">${['Hospedagem', 'Transporte', 'Alimentação', 'Passeios', 'Outros'].map(label => `<option value="${label}"></option>`).join('')}</datalist>`)}${field('<label for="expense-status">Situação da compra</label>', `<select id="expense-status" name="status">${options([['confirmed', 'Compra ou reserva'], ['planned', 'Planejada'], ['cancelled', 'Cancelada']], original?.status || 'confirmed')}</select>`)}${field('<label for="expense-incurred">Data da compra <small>opcional</small></label>', `<input id="expense-incurred" name="incurred_on" type="date" value="${esc(original?.incurred_on || '')}">`)}${field('<label for="expense-payment-status">Cobrança</label>', `<select id="expense-payment-status" name="payment_status">${options([['unknown', 'A confirmar'], ['card_charged', 'Cobrado no cartão'], ['on_site', 'Pagamento na hospedagem'], ['paid', 'Pago ao fornecedor'], ['partial', 'Pagamento parcial']], original?.payment_status || 'unknown')}</select>`)}<div class="field full"><div class="allocation-toolbar"><h3>Cota de cada família</h3><button class="button small" type="button" data-form-action="split-equal">Dividir igualmente</button></div>${allocationRows(original?.allocations || [])}<p id="allocation-total" class="form-help" role="status"></p></div>${field('<label for="installment-kind">Calendário do acerto</label>', `<select id="installment-kind" name="schedule_kind">${options([['supplier', 'Pagamento único ao fornecedor'], ['card', 'Parcelas do cartão'], ['family_reimbursement', 'Parcelas combinadas entre famílias'], ['to_confirm', 'Parcelas a confirmar']], mode)}</select>`, true)}<div id="supplier-settings" class="field full"${plan ? ' hidden' : ''}><label for="expense-due">Data prevista do pagamento</label><input id="expense-due" name="due_on" type="date" value="${esc(original?.due_on || '')}"></div><div id="installment-settings" class="field full"${plan ? '' : ' hidden'}><div class="form-grid">${field('<label for="installment-payer">Responsável pelas parcelas</label>', `<select id="installment-payer"><option value="">Selecionar</option>${familyOptions(plan?.payer_family_id || payer(original))}</select>`)}${field('<label for="installment-count">Quantidade de parcelas</label>', `<input id="installment-count" type="number" min="1" max="36" value="${Number(plan?.count || 1)}">`)}${field('<label for="installment-first-month">Primeiro mês</label>', `<input id="installment-first-month" type="month" value="${esc(plan?.items?.[0]?.due_month || plan?.items?.[0]?.due_on?.slice(0, 7) || today().slice(0, 7))}">`)}${field('', '<button class="button small" type="button" data-form-action="generate-installments">Gerar parcelas iguais</button>')}</div>${isComposite(original) ? '<p class="form-help">Esta compra reúne faturas com valores próprios. As parcelas cadastradas ficam preservadas; a divisão igual exige escolher o acordo entre famílias.</p>' : ''}<div id="installment-rows" class="table-scroll"></div><p id="installment-total" class="form-help" role="status"></p><label><input id="installment-confirmed" type="checkbox"${plan?.confirmed ? ' checked' : ''}> Calendário confirmado</label></div>${field('<label for="expense-notes">Observações <small>opcional</small></label>', `<textarea id="expense-notes" name="notes" maxlength="5000">${esc(original?.notes || '')}</textarea>`, true)}<details class="field full"><summary>Moeda e composição do preço</summary><div class="form-grid">${field('<label for="expense-currency">Moeda original</label>', `<select id="expense-currency" name="currency">${options([['BRL', 'Real (BRL)'], ['JPY', 'Iene (JPY)'], ['USD', 'Dólar (USD)']], original?.currency || 'BRL')}</select>`)}${field('<label for="expense-original">Valor na moeda original <small>opcional</small></label>', `<input id="expense-original" name="original_amount" inputmode="decimal" value="${esc(originalReference)}">`)}${field('<label for="expense-estimate">Estimativa da reserva em reais (R$)</label>', `<input id="expense-estimate" name="estimate" inputmode="decimal" value="${amount(pricing.estimate_cents ?? original?.total_cents)}">`)}${field('', `<label><input name="final_confirmed" type="checkbox" id="pricing-final"${pricing.final_confirmed ? ' checked' : ''}> Cobrança, IOF e taxas discriminados</label>`)}${field('<label for="card-principal">Cobrança em reais, antes das taxas (R$)</label>', `<input id="card-principal" name="card_principal" inputmode="decimal" value="${amount(pricing.card_principal_cents)}">`)}${field('<label for="card-iof">IOF (R$)</label>', `<input id="card-iof" name="iof" inputmode="decimal" value="${amount(pricing.iof_cents)}">`)}${field('<label for="card-other">Outras taxas (R$)</label>', `<input id="card-other" name="other_fees" inputmode="decimal" value="${amount(pricing.other_fees_cents)}">`)}</div></details></div>`;
      open(original ? 'Editar compra' : 'Registrar compra', body, { form: 'expense-form', actions: cancelButton + '<button type="submit" class="button primary">Salvar compra</button>', eyebrow: 'COMPRAS E RESERVAS' });
      installmentRows(plan?.items || []);
      updateSums();
    }

    function expenseDetail(id) {
      const expense = findExpense(id);
      if (!expense) return;
      active = { type: 'expense-detail', original: clone(expense) };
      const source = expense.source || {};
      const receiptIds = [...new Set([expense.receipt_id, source.receipt_id, source.reservation_receipt_id, source.cost_summary_receipt_id, ...(source.card_components || []).map(component => component.receipt_id)].filter(Boolean))];
      const receipts = receiptIds.map(id => receipt(id, (data().receipts || []).find(r => r.id === id)?.label || 'Abrir comprovante')).join(' ');
      const pricing = { ...source.pricing, ...expense.pricing };
      const plan = expense.installment_plan;
      const statuses = { confirmed: 'Compra ou reserva', planned: 'Planejada', cancelled: 'Cancelada' };
      const body = detailRow('Valor total', money(expense.total_cents)) + detailRow('Responsável', esc(familyName(payer(expense)))) + detailRow('Situação', esc(statuses[expense.status] || expense.status)) + detailRow('Data da compra', esc(date(expense.incurred_on))) + detailRow('Pagamento previsto', expense.due_on ? esc(date(expense.due_on)) : 'Conforme calendário') + `<h3>Cotas das famílias</h3>${(expense.allocations || []).map(a => detailRow(familyName(a.family_id), money(a.amount_cents))).join('')}` + (plan ? `<h3>${plan.kind === 'family_reimbursement' ? 'Parcelas combinadas entre famílias' : 'Calendário das parcelas'}</h3><div class="table-scroll"><table><thead><tr><th>Parcela</th><th>Mês</th><th>Valor</th></tr></thead><tbody>${(plan.items || []).map((item, index) => `<tr><td>${index + 1}/${plan.count}</td><td>${esc(item.due_on ? date(item.due_on) : monthName(item.due_month))}</td><td>${money(item.amount_cents)}</td></tr>`).join('')}</tbody></table></div>` : '') + (source.card_components?.length ? `<details><summary>Lançamentos originais do cartão</summary>${source.card_components.map(component => detailRow(component.title || 'Lançamento', (component.kind === 'refund' ? '- ' : '') + money(component.amount_cents))).join('')}</details>` : '') + (Object.keys(pricing).length ? `<details><summary>Composição do preço</summary>${Number.isSafeInteger(pricing.estimate_cents) ? detailRow('Estimativa da reserva', money(pricing.estimate_cents)) : ''}${['card_principal_cents', 'iof_cents', 'other_fees_cents'].map((key, index) => Number.isSafeInteger(pricing[key]) ? detailRow(['Cobrança em reais', 'IOF', 'Outras taxas'][index], money(pricing[key])) : '').join('')}</details>` : '') + (expense.notes ? `<h3>Observações</h3><p class="detail-notes">${esc(expense.notes).replace(/\n/g, '<br>')}</p>` : '') + (receipts ? `<h3>Comprovantes</h3>${receipts}` : '');
      open(expense.title, body, { actions: closeButton + (editable() ? `<button type="button" class="button" data-form-action="edit-expense" data-id="${esc(expense.id)}">Editar compra</button>` : '') });
    }

    function voidTransfer(id) {
      const transfer = findTransfer(id);
      if (!editable() || !transfer || transfer.voided_at) return;
      active = { type: 'void-transfer', original: clone(transfer) };
      open('Anular Pix', `<p>${esc(familyName(transfer.from_id))} enviou ${money(transfer.amount_cents)} para ${esc(familyName(transfer.to_id))}. O registro original permanecerá no histórico.</p>${field('<label for="void-reason">Motivo da anulação</label>', '<textarea id="void-reason" name="reason" required minlength="5" maxlength="1000"></textarea>', true)}`, { form: 'void-transfer-form', actions: cancelButton + '<button type="submit" class="button danger">Anular Pix</button>' });
    }
    function password() {
      active = { type: 'password' };
      open('Trocar minha senha', `<div class="form-grid">${field('<label for="new-password">Nova senha</label>', '<input id="new-password" name="password" type="password" autocomplete="new-password" minlength="12" required><small>Use pelo menos 12 caracteres.</small>', true)}${field('<label for="confirm-password">Repita a nova senha</label>', '<input id="confirm-password" name="confirm" type="password" autocomplete="new-password" minlength="12" required>', true)}</div>`, { form: 'password-form', actions: cancelButton + '<button type="submit" class="button primary">Salvar senha</button>' });
    }

    function collectExpense(form) {
      const values = new FormData(form);
      const value = key => String(values.get(key) || '').trim();
      const original = active.original;
      const total = parse(value('total'));
      if (!Number.isSafeInteger(total) || total <= 0) throw new Error('Informe um valor total maior que zero, com até duas casas decimais.');
      const allocations = $$('.allocation-input').map(input => ({ family_id: input.dataset.family, amount_cents: parse(input.value) }));
      if (allocations.some(a => !Number.isSafeInteger(a.amount_cents) || a.amount_cents < 0) || allocations.reduce((sum, a) => sum + a.amount_cents, 0) !== total) throw new Error('A soma das cotas precisa ser igual ao valor total.');
      const kind = $('#installment-kind').value;
      let installment_plan = null;
      if (kind !== 'supplier') {
        const items = installmentItems();
        const count = Number($('#installment-count').value);
        const confirmed = $('#installment-confirmed').checked;
        const payer_family_id = $('#installment-payer').value || null;
        if (!Number.isInteger(count) || count < 1 || count > 36 || count !== items.length) throw new Error('Confira a quantidade de parcelas ou gere o calendário.');
        if (items.some(i => !Number.isSafeInteger(i.amount_cents) || i.amount_cents <= 0) || items.reduce((sum, i) => sum + i.amount_cents, 0) !== total) throw new Error('A soma das parcelas precisa ser igual ao valor total.');
        if (items.some(i => i.due_on && !validDay(i.due_on) || i.due_month && !validMonth(i.due_month) || i.due_on && i.due_month && i.due_on.slice(0, 7) !== i.due_month)) throw new Error('Confira o mês e a data de cada parcela.');
        if (confirmed && (kind === 'to_confirm' || !payer_family_id || items.some(i => !i.due_on && !i.due_month))) throw new Error('Para confirmar o calendário, informe responsável e mês de cada parcela.');
        installment_plan = { ...clone(original?.installment_plan), kind, count, confirmed, payer_family_id, items };
      }
      const previousPricing = { ...original?.source?.pricing, ...original?.pricing };
      const pricing = { ...previousPricing, estimate_cents: value('estimate') ? parse(value('estimate')) : previousPricing.estimate_cents ?? total,
        final_confirmed: values.get('final_confirmed') === 'on' };
      for (const [key, fieldName] of [['card_principal_cents', 'card_principal'], ['iof_cents', 'iof'], ['other_fees_cents', 'other_fees']]) {
        pricing[key] = value(fieldName) ? parse(value(fieldName)) : previousPricing[key] ?? null;
        if (pricing[key] !== null && (!Number.isSafeInteger(pricing[key]) || pricing[key] < 0)) throw new Error('Confira os valores da composição do preço.');
      }
      if (!Number.isSafeInteger(pricing.estimate_cents) || pricing.estimate_cents <= 0) throw new Error('Confira a estimativa da reserva.');
      if (pricing.final_confirmed && [pricing.card_principal_cents, pricing.iof_cents, pricing.other_fees_cents].some(v => !Number.isSafeInteger(v) || v < 0)) throw new Error('Informe a cobrança em reais, o IOF e as outras taxas para detalhar o preço final.');
      if (pricing.final_confirmed && pricing.card_principal_cents + pricing.iof_cents + pricing.other_fees_cents !== total) throw new Error('Cobrança, IOF e taxas precisam somar o valor total.');
      const originalReference = value('original_amount');
      const originalAmount = originalReference.includes(',') ? originalReference.replace(/\./g, '').replace(',', '.') : originalReference;
      if (originalAmount && (!/^\d+(?:\.\d{1,8})?$/.test(originalAmount) || Number(originalAmount) <= 0)) throw new Error('Confira o valor na moeda original.');
      const body = { title: value('title'), category: value('category'), total_cents: total, allocations,
        declared_payer_family_id: value('declared_payer_family_id') || null, installment_plan, pricing,
        payment_status: value('payment_status'), incurred_on: value('incurred_on') || null, due_on: value('due_on') || null,
        status: value('status'), notes: value('notes'), currency: value('currency'), original_amount: originalAmount || null,
        verified: original ? Boolean(original.verified) : true };
      if (original) {
        body.version = Number(original.version);
        // The API merges these fields into the original and retains its source.
        // Optional legacy reimbursement plans must remain compatible with shares.
        const previousPlans = original.reimbursement_plans || [];
        const compatiblePlans = previousPlans.filter(plan => Number(plan.total_cents) <= (allocations.find(a => a.family_id === plan.from_family_id)?.amount_cents || 0));
        if (compatiblePlans.length !== previousPlans.length) body.reimbursement_plans = compatiblePlans;
      }
      return body;
    }

    async function submit(event) {
      const form = event.target.closest('form');
      if (!form || !content.contains(form) || busy) return;
      event.preventDefault();
      if (active?.type !== 'password' && !editable()) return error('Este acesso permite consultar os registros.');
      if (!form.reportValidity()) return;
      const values = new FormData(form);
      const value = key => String(values.get(key) || '').trim();
      let path, body, method = 'POST';
      try {
        if (active?.type === 'transfer') {
          const amount_cents = parse(value('amount'));
          const date_unknown = values.get('date_unknown') === 'on';
          const paid_on = date_unknown ? null : value('paid_on');
          if (!Number.isSafeInteger(amount_cents) || amount_cents <= 0) throw new Error('Informe um valor maior que zero, com até duas casas decimais.');
          if (value('from_id') === value('to_id')) throw new Error('Quem pagou e quem recebeu precisam ser famílias diferentes.');
          if (!date_unknown && (!validDay(paid_on) || paid_on > today())) throw new Error('Informe a data do Pix até hoje.');
          if (date_unknown && !active.original) throw new Error('Informe a data do Pix.');
          body = { from_id: value('from_id'), to_id: value('to_id'), amount_cents, paid_on, date_unknown, notes: value('notes') };
          path = active.original ? '/api/transfers/' + encodeURIComponent(active.original.id) : '/api/transfers';
          if (active.original) { method = 'PUT'; body.version = Number(active.original.version || 1); }
        } else if (active?.type === 'expense') {
          body = collectExpense(form);
          path = active.original ? '/api/expenses/' + encodeURIComponent(active.original.id) : '/api/expenses';
          if (active.original) method = 'PUT';
        } else if (active?.type === 'void-transfer') {
          if (value('reason').length < 5) throw new Error('Descreva o motivo com pelo menos cinco caracteres.');
          path = '/api/transfers/' + encodeURIComponent(active.original.id);
          method = 'DELETE'; body = { reason: value('reason') };
        } else if (active?.type === 'password') {
          const passwordValue = String(values.get('password') || '');
          if (passwordValue.length < 12) throw new Error('Use uma senha com pelo menos 12 caracteres.');
          if (passwordValue !== String(values.get('confirm') || '')) throw new Error('As duas senhas precisam ser iguais.');
          path = '/api/password'; body = { password: passwordValue };
        } else return;
        const type = active.type;
        busy = true;
        $$('button').forEach(button => { button.disabled = true; });
        try { await request(path, { method, body: JSON.stringify(body) }); }
        finally { busy = false; $$('button').forEach(button => { button.disabled = false; }); }
        dialog.close();
        try { await onSaved(); notify(type === 'password' ? 'Senha alterada.' : type === 'void-transfer' ? 'Pix anulado. Os saldos foram atualizados.' : 'Registro salvo. Os saldos foram atualizados.'); }
        catch { notify('Registro salvo. Recarregue a página para consultar os saldos atualizados.'); }
      } catch (cause) { error(cause.message || 'Não foi possível salvar o registro.'); }
    }

    content.addEventListener('submit', submit);
    content.addEventListener('click', event => {
      const button = event.target.closest('[data-form-action]');
      if (!button || !content.contains(button) || busy) return;
      const action = button.dataset.formAction;
      if (action === 'close') close();
      else if (action === 'edit-transfer') transfer({ id: button.dataset.id });
      else if (action === 'void-transfer') voidTransfer(button.dataset.id);
      else if (action === 'edit-expense') expense(button.dataset.id);
      else if (action === 'split-equal') splitEqual();
      else if (action === 'generate-installments') generateInstallments();
    });
    content.addEventListener('input', event => {
      if (event.target.matches('.allocation-input, .installment-amount, #expense-total')) updateSums();
    });
    content.addEventListener('change', event => {
      if (event.target.id === 'installment-kind') {
        syncScheduleMode();
      }
      if (event.target.id === 'transfer-date-unknown') {
        $('#transfer-date').disabled = event.target.checked;
        $('#transfer-date').required = !event.target.checked;
      }
      if (event.target.matches('.installment-due') && event.target.value) event.target.closest('.installment-row').querySelector('.installment-month').value = event.target.value.slice(0, 7);
      if (event.target.matches('.installment-month')) {
        const due = event.target.closest('.installment-row').querySelector('.installment-due');
        if (due.value && due.value.slice(0, 7) !== event.target.value) due.value = '';
      }
      if (event.target.id === 'expense-payer' && !$('#installment-payer')?.value) $('#installment-payer').value = event.target.value;
    });
    dialog.addEventListener('cancel', event => { if (busy) event.preventDefault(); });
    return Object.freeze({ transfer, expense, expenseDetail, transferDetail, password, close });
  }
  window.jp27Forms = Object.freeze({ setup });
})();
