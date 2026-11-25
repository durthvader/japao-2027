'use strict';

// Read-only balances by the family responsible for each purchase.
// Actual transfers stay separate from schedules and purchase reimbursements.
(() => {
  const list = value => Array.isArray(value) ? value : [];
  const integer = value => Number.isSafeInteger(value);
  const positive = value => integer(value) && value > 0;
  const compare = (a, b) => String(a).localeCompare(String(b));
  const sum = values => values.reduce((total, value) => total + value, 0);
  const monthOf = value => typeof value === 'string' && /^(?!0000)\d{4}-(0[1-9]|1[0-2])$/.test(value) ? value : null;
  const dayOf = value => {
    if (typeof value !== 'string' || !/^(?!0000)\d{4}-\d{2}-\d{2}$/.test(value)) return null;
    const parsed = new Date(value + 'T00:00:00Z');
    return !Number.isNaN(parsed.getTime()) && parsed.toISOString().slice(0, 10) === value ? value : null;
  };
  const pairKey = (owner, other) => JSON.stringify([owner, other]);
  const payerOf = expense => expense.declared_payer_family_id || expense.source?.declared_payer_family_id ||
    expense.installment_plan?.payer_family_id || list(expense.payments).find(p => !p.voided_at && p.kind !== 'refund')?.family_id || null;

  function addMonths(value, offset) {
    if (!monthOf(value) || !integer(offset)) throw new Error('Informe um mês válido para consultar os prazos.');
    const absolute = Number(value.slice(0, 4)) * 12 + Number(value.slice(5, 7)) - 1 + offset;
    const year = Math.floor(absolute / 12), calendar = absolute % 12 + 1;
    if (year < 1 || year > 9999) throw new Error('O mês informado está fora do período permitido.');
    return String(year).padStart(4, '0') + '-' + String(calendar).padStart(2, '0');
  }

  // Allocate the accumulated purchase once; month shares are marginal changes.
  function allocate(amount, allocations) {
    const denominator = BigInt(sum(allocations.map(a => a.amount_cents)));
    const absolute = BigInt(Math.abs(amount)), direction = amount < 0 ? -1 : 1;
    const parts = allocations.map(a => ({ id: a.family_id,
      amount: Number(absolute * BigInt(a.amount_cents) / denominator),
      remainder: absolute * BigInt(a.amount_cents) % denominator }));
    let missing = Math.abs(amount) - sum(parts.map(part => part.amount));
    parts.sort((a, b) => a.remainder === b.remainder ? compare(a.id, b.id) : a.remainder > b.remainder ? -1 : 1);
    for (const part of parts) if (missing-- > 0) part.amount++;
    return Object.fromEntries(parts.map(part => [part.id, direction * part.amount]));
  }

  function build(data = {}, options = {}) {
    const asOf = dayOf(typeof data.as_of === 'string' ? data.as_of.slice(0, 10) : null);
    if (!asOf) throw new Error('Informe uma data válida para consultar as contas.');
    const month = options.month == null ? asOf.slice(0, 7) : monthOf(options.month);
    if (!month) throw new Error('Informe um mês válido para consultar os prazos.');
    const nextMonth = addMonths(month, 1), remainingStart = addMonths(month, 2);
    const families = list(data.families).map(family => ({ id: String(family.id), name: String(family.name || family.id) }));
    const familyMap = new Map(families.map(family => [family.id, family]));
    if (familyMap.size !== families.length) throw new Error('Há famílias repetidas no cadastro.');
    const warnings = [], warningSet = new Set(), partialOwners = new Set();
    let partial = false, unknownOwner = false;
    const warn = message => { partial = true; if (!warningSet.has(message)) { warningSet.add(message); warnings.push(message); } };
    const name = id => familyMap.get(id)?.name || 'Família a confirmar';
    const transferSeen = new Map(), conflictingTransfers = new Set();
    for (const [index, transfer] of list(data.transfers).entries()) {
      if (!transfer || transfer.voided_at) continue;
      const id = String(transfer.id || 'transfer-' + index);
      const from = String(transfer.from_id || transfer.from_family_id || '');
      const to = String(transfer.to_id || transfer.to_family_id || '');
      if (!positive(transfer.amount_cents) || !familyMap.has(from) || !familyMap.has(to) || from === to) {
        warn('Há uma transferência com valor ou família a conferir.');
        continue;
      }
      const paidOn = transfer.date_unknown ? null : dayOf(transfer.paid_on || transfer.date);
      if (paidOn && paidOn > asOf) { warn('Há uma transferência com data futura. Confira o registro antes de incluí-la no acerto.'); continue; }
      const normalized = { ...transfer, id, from_id: from, to_id: to,
        from_name: name(from), to_name: name(to), from: name(from), to: name(to),
        paid_on: paidOn, date: paidOn, month: paidOn?.slice(0, 7) || null };
      const previous = transferSeen.get(id);
      if (previous && JSON.stringify([previous.from_id, previous.to_id, previous.amount_cents, previous.paid_on]) !==
          JSON.stringify([from, to, normalized.amount_cents, paidOn])) conflictingTransfers.add(id);
      else if (!previous) transferSeen.set(id, normalized);
    }
    if (conflictingTransfers.size) warn('Há transferências repetidas com dados diferentes. Confira os registros.');
    const transfers = [...transferSeen.values()].filter(transfer => !conflictingTransfers.has(transfer.id))
      .sort((a, b) => compare(a.paid_on || '9999', b.paid_on || '9999') || compare(a.created_at || '', b.created_at || '') || compare(a.id, b.id));
    const transfersByMonth = new Map(), undatedTransfers = [];
    const paidByPair = new Map();
    for (const transfer of transfers) {
      const key = pairKey(transfer.to_id, transfer.from_id);
      paidByPair.set(key, (paidByPair.get(key) || 0) + transfer.amount_cents);
      if (!transfer.month) { undatedTransfers.push(transfer); continue; }
      if (!transfersByMonth.has(transfer.month)) transfersByMonth.set(transfer.month, []);
      transfersByMonth.get(transfer.month).push(transfer);
    }
    if (undatedTransfers.length) warn('Há Pix sem data. Eles entram no total pago e aparecem separados no histórico.');

    const expenseMap = new Map(), ownerIds = new Set();
    for (const expense of list(data.expenses)) {
      if (!expense || expense.id == null) { warn('Há uma compra sem identificação. Confira o cadastro.'); continue; }
      const id = String(expense.id), owner = payerOf(expense) == null ? null : String(payerOf(expense));
      if (owner && familyMap.has(owner)) ownerIds.add(owner);
      if (expenseMap.has(id)) { warn('Há compras repetidas no cadastro. Confira os registros.'); partialOwners.add(owner); continue; }
      if (!owner || !familyMap.has(owner)) { unknownOwner = true; warn('Há uma compra com responsável a confirmar.'); continue; }
      const allocations = list(expense.allocations).map(a => ({ family_id: String(a.family_id), amount_cents: a.amount_cents }));
      const valid = positive(expense.total_cents) && allocations.length > 0 &&
        new Set(allocations.map(a => a.family_id)).size === allocations.length &&
        allocations.every(a => familyMap.has(a.family_id) && integer(a.amount_cents) && a.amount_cents >= 0) &&
        sum(allocations.map(a => a.amount_cents)) === expense.total_cents;
      if (!valid || expense.verified !== true) {
        partialOwners.add(owner);
        warn(!valid ? 'Há uma compra cujo rateio precisa de conferência. Os valores dessa compra ficam fora do resumo.' :
          'Há compras em conferência. O resumo inclui as compras já revisadas.');
        continue;
      }
      expenseMap.set(id, { expense, owner, allocations, movements: [], partial: false });
    }

    let cashflow = data;
    if (!Array.isArray(data.monthly_cashflow) && !Array.isArray(data.unscheduled_cashflow) && window.jp27Cashflow?.build) {
      cashflow = window.jp27Cashflow.build(list(data.expenses), list(data.transfers), families, asOf,
        { period_basis: 'month', settlement_month: month });
    }
    const movements = [...list(cashflow.monthly_cashflow).flatMap(bucket => list(bucket.movements).map(movement => ({ movement, bucket: monthOf(bucket.month) }))),
      ...list(cashflow.unscheduled_cashflow).map(movement => ({ movement, bucket: null }))];
    const seen = new Map(), conflicts = new Set();
    for (const [index, entry] of movements.entries()) {
      const movement = entry.movement;
      if (!movement || movement.voided_at || !['card', 'supplier', 'family_accrual'].includes(movement.kind)) continue;
      const state = expenseMap.get(String(movement.expense_id));
      if (!state) continue;
      const id = String(movement.id || 'movement-' + index);
      const from = movement.from_family_id == null ? null : String(movement.from_family_id);
      const to = movement.to_family_id == null ? null : String(movement.to_family_id);
      const owner = from || to, refund = !from && Boolean(to);
      const date = dayOf(movement.date);
      const calendar = movement.payment_unknown ? null : date?.slice(0, 7) || monthOf(movement.month) || entry.bucket;
      if (!positive(movement.amount_cents) || !familyMap.has(owner) || (from && to) || owner !== state.owner) {
        state.partial = true;
        warn('Há pagamentos ao fornecedor com responsável ou valor a conferir. Confira a compra.');
        continue;
      }
      const normalized = { id, expense_id: String(movement.expense_id), month: calendar,
        date, owner, amount: movement.amount_cents * (refund ? -1 : 1) };
      const previous = seen.get(id);
      if (previous && JSON.stringify(previous) !== JSON.stringify(normalized)) conflicts.add(id);
      else if (!previous) seen.set(id, normalized);
    }
    for (const [id, movement] of seen) {
      const state = expenseMap.get(movement.expense_id);
      if (conflicts.has(id)) { state.partial = true; warn('Há parcelas repetidas com dados diferentes. Confira os vencimentos.'); continue; }
      state.movements.push(movement);
    }

    const obligations = new Map(), knownMonths = new Set();
    const obligation = (owner, other) => {
      const key = pairKey(owner, other);
      if (!obligations.has(key)) obligations.set(key, { gross: 0, current: 0, next: 0, remaining: 0, unscheduled: 0, partial: false });
      return obligations.get(key);
    };
    for (const state of expenseMap.values()) {
      const { expense, owner, allocations } = state;
      const dated = new Map();
      let allFunding = 0;
      for (const movement of state.movements) {
        allFunding += movement.amount;
        if (movement.month) {
          knownMonths.add(movement.month);
          dated.set(movement.month, (dated.get(movement.month) || 0) + movement.amount);
        }
      }
      // A cancellation keeps the supplier amount still awaiting its refund.
      const total = expense.status === 'cancelled' ? Math.max(0, allFunding) : expense.total_cents;
      const grossShares = allocate(total, allocations);
      let accumulated = 0, before = allocate(0, allocations);
      for (const calendar of [...dated.keys()].sort(compare)) {
        accumulated += dated.get(calendar);
        if (accumulated < 0 || accumulated > expense.total_cents) {
          state.partial = true;
          warn('O calendário de uma compra precisa de conferência. Parte do valor fica sem prazo definido.');
          accumulated = Math.max(0, Math.min(expense.total_cents, accumulated));
        }
        const after = allocate(accumulated, allocations);
        for (const family of families) {
          if (family.id === owner) continue;
          const share = (after[family.id] || 0) - (before[family.id] || 0);
          const row = obligation(owner, family.id);
          if (calendar <= month) row.current += share;
          else if (calendar === nextMonth) row.next += share;
          else row.remaining += share;
        }
        before = after;
      }
      for (const family of families) {
        if (family.id === owner) continue;
        const row = obligation(owner, family.id), gross = grossShares[family.id] || 0;
        const unknown = gross - (before[family.id] || 0);
        row.gross += gross;
        row.remaining += unknown;
        row.unscheduled += unknown;
        row.partial ||= state.partial || unknown !== 0;
        if (unknown !== 0) warn('Há valores sem mês definido. Eles entram no saldo total e ficam identificados nos meses restantes.');
      }
      if (state.partial) partialOwners.add(owner);
    }

    const selectedIds = options.creditorIds == null ? families.filter(family => ownerIds.has(family.id)).map(family => family.id) :
      [...new Set(list(options.creditorIds).map(String))];
    if (selectedIds.some(id => !familyMap.has(id))) throw new Error('Escolha responsáveis cadastrados para consultar as contas.');
    const creditors = selectedIds.map(owner => {
      const orderedFamilies = families.filter(family => family.id !== owner).sort((a, b) => Number(ownerIds.has(a.id)) - Number(ownerIds.has(b.id)));
      const rows = orderedFamilies.map(family => {
        const own = obligation(owner, family.id), reverse = obligation(family.id, owner);
        const paid = paidByPair.get(pairKey(owner, family.id)) || 0;
        const sent = paidByPair.get(pairKey(family.id, owner)) || 0;
        const bilateral = ownerIds.has(family.id);
        const balance = own.gross - reverse.gross - paid + sent;
        const creditOnly = !bilateral && balance < 0;
        let current, next, remaining, unscheduled;
        if (bilateral) {
          // The group offsets both complete quotas now, including future costs.
          current = balance; next = 0; remaining = 0; unscheduled = own.unscheduled - reverse.unscheduled;
        } else if (creditOnly) {
          // Surplus is held for later purchases, not a payment due back today.
          current = 0; next = 0; remaining = balance; unscheduled = 0;
        } else {
          const netPaid = paid - sent;
          current = Math.max(0, own.current - netPaid);
          // A refund or largest-remainder allocation can reduce the next
          // accumulated share. Keep that marginal credit in its actual month.
          next = Math.max(0, own.current + own.next - netPaid) - current;
          remaining = balance - current - next;
          unscheduled = Math.min(Math.max(0, remaining), Math.max(0, own.unscheduled));
        }
        const rowPartial = unknownOwner || partialOwners.has(owner) || partialOwners.has(family.id) || own.partial || reverse.partial;
        return { family_id: family.id, name: family.name, gross_cents: own.gross, paid_cents: paid,
          sent_cents: sent, reverse_gross_cents: reverse.gross, balance_cents: balance, balance_known_cents: balance,
          current_cents: current, next_cents: next, remaining_cents: remaining, unscheduled_cents: unscheduled,
          advance_cents: Math.max(0, paid - sent - own.current), held_credit_cents: creditOnly ? -balance : 0,
          bilateral, credit_only: creditOnly, partial: rowPartial };
      });
      const totals = Object.fromEntries(['gross_cents', 'paid_cents', 'sent_cents', 'balance_cents', 'current_cents', 'next_cents', 'remaining_cents']
        .map(field => [field, sum(rows.map(row => row[field]))]));
      return { family_id: owner, name: name(owner), rows, totals, partial: rows.some(row => row.partial) };
    });
    return { as_of: asOf, month, next_month: nextMonth, remaining_start_month: remainingStart,
      last_month: [...knownMonths].sort(compare).at(-1) || month, creditors, warnings, partial,
      transfers_by_month: [...transfersByMonth.entries()].sort(([a], [b]) => compare(a, b))
        .map(([calendar, rows]) => ({ month: calendar, transfers: rows, total_cents: sum(rows.map(row => row.amount_cents)), count: rows.length })),
      undated_transfers: undatedTransfers, transferred_cents: sum(transfers.map(row => row.amount_cents)),
      active_transfer_count: transfers.length, excluded_transfer_ids: [...conflictingTransfers] };
  }

  window.jp27CreditorSummary = Object.freeze({ build, addMonths });
})();
