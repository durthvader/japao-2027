'use strict';
(() => {
  const error = (message, status = 400) => Object.assign(new Error(message), { status });
  const currentDay = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Fortaleza', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  function allocate(paid, allocations) {
    const total = allocations.reduce((sum, a) => sum + a.amount_cents, 0);
    if (!total) return Object.fromEntries(allocations.map(a => [a.family_id, 0]));
    const denominator = BigInt(total), p = BigInt(paid);
    const shares = allocations.map(a => ({ id: a.family_id, amount: Number(p * BigInt(a.amount_cents) / denominator), remainder: p * BigInt(a.amount_cents) % denominator }));
    let missing = paid - shares.reduce((sum, a) => sum + a.amount, 0);
    shares.sort((a, b) => a.remainder === b.remainder ? a.id.localeCompare(b.id) : a.remainder > b.remainder ? -1 : 1);
    for (const share of shares) { if (missing-- > 0) share.amount++; }
    return Object.fromEntries(shares.map(a => [a.id, a.amount]));
  }
  function dashboard(value, asOf = currentDay(), options = {}) {
    if (!window.jp27Cashflow?.build || !window.jp27Reconciliation?.build) throw error('Atualize a página para carregar o encontro de contas.', 503);
    const data = value.data, settings = data.settings || {}, families = data.families || [];
    const periodBasis = options.period_basis === 'day' ? 'day' : 'month';
    const settlementMonth = asOf.slice(0, 7);
    const settlementCutoff = periodBasis === 'month' ? new Date(Date.UTC(Number(settlementMonth.slice(0, 4)), Number(settlementMonth.slice(5, 7)), 0)).toISOString().slice(0, 10) : asOf;
    const balances = Object.fromEntries(families.map(f => [f.id, { family_id: f.id, name: f.name, paid_cents: 0, share_paid_cents: 0, sent_cents: 0, received_cents: 0, balance_cents: 0, future_cents: 0 }]));
    const summary = { committed_cents: 0, paid_cents: 0, pending_cents: 0, unverified_count: 0, unverified_cents: 0 };
    const warnings = [...(settings.warnings || [])];
    const transfers = (data.transfers || []).map(t => ({ ...t, from: balances[t.from_id]?.name || '', to: balances[t.to_id]?.name || '' }));
    const purchaseViews = (data.expenses || []).map(expense => {
      const payments = (data.payments || []).filter(p => p.expense_id === expense.id);
      const active = payments.filter(p => !p.voided_at && (!p.paid_on || p.paid_on <= asOf));
      const purchaseNet = active.reduce((sum, p) => sum + p.amount_cents * (p.kind === 'refund' ? -1 : 1), 0);
      // A card purchase is the full commitment, not a paid bank installment.
      const recordedPaid = active.filter(p => !p.initial_assumption && p.method !== 'card_purchase')
        .reduce((sum, p) => sum + p.amount_cents * (p.kind === 'refund' ? -1 : 1), 0);
      const payer = expense.declared_payer_family_id || expense.source?.declared_payer_family_id || null;
      const paymentStatus = expense.payment_status || expense.source?.payment_status || (active.some(p => p.method === 'card_purchase') ? 'card_charged' : purchaseNet >= expense.total_cents ? 'paid' : purchaseNet > 0 ? 'partial' : 'on_site');
      const scheduleCheck = window.jp27Cashflow.cardScheduleCheck?.(expense) || null;
      return { ...expense, declared_payer_family_id: payer, payment_status: paymentStatus, payments, schedule_check: scheduleCheck,
        recorded_paid_cents: recordedPaid, paid_cents: recordedPaid,
        pending_cents: expense.status === 'cancelled' ? 0 : expense.total_cents - recordedPaid };
    });
    // Use the same dated movements for the totals, family balances and calendar.
    // Future installments never enter "paid", even when the purchase is charged.
    const cashflow = window.jp27Cashflow.build(purchaseViews, transfers, families, asOf, { period_basis: periodBasis, settlement_month: settlementMonth });
    const externalMovements = [...(cashflow.monthly_cashflow || []).flatMap(m => m.movements), ...(cashflow.unscheduled_cashflow || [])]
      .filter(m => m.kind !== 'reimbursement');
    const expenses = purchaseViews.map(expense => {
      const external = externalMovements.filter(m => m.expense_id === expense.id);
      const past = external.filter(m => m.scope === 'historical');
      const contributions = Object.fromEntries(families.map(f => [f.id, 0]));
      past.forEach(movement => {
        if (balances[movement.from_family_id]) contributions[movement.from_family_id] += movement.amount_cents;
        if (balances[movement.to_family_id]) contributions[movement.to_family_id] -= movement.amount_cents;
      });
      const paid = Object.values(contributions).reduce((sum, amount) => sum + amount, 0);
      const assumedDue = past.filter(m => m.kind === 'supplier' && m.assumed_paid).reduce((sum, m) => sum + m.amount_cents, 0);
      const pending = expense.status === 'cancelled' ? 0 : expense.total_cents - paid;
      const cards = external.filter(m => m.kind === 'card');
      const cardProgress = expense.payment_status !== 'on_site' && expense.installment_plan?.kind === 'card' ? {
        count: expense.installment_plan.count,
        matured_count: cards.filter(m => m.scope === 'historical').length,
        matured_cents: cards.filter(m => m.scope === 'historical').reduce((sum, m) => sum + m.amount_cents, 0),
        future_count: cards.filter(m => m.scope === 'future').length,
        future_cents: cards.filter(m => m.scope === 'future').reduce((sum, m) => sum + m.amount_cents, 0)
      } : null;
      if (!expense.verified) {
        summary.unverified_count++;
        if (expense.status !== 'cancelled') summary.unverified_cents += expense.total_cents;
      } else {
        summary.paid_cents += paid;
        if (expense.status !== 'cancelled') { summary.committed_cents += expense.total_cents; summary.pending_cents += pending; }
        const shares = allocate(paid, expense.allocations);
        Object.entries(contributions).forEach(([family, amount]) => { balances[family].paid_cents += amount; });
        expense.allocations.forEach(a => { balances[a.family_id].share_paid_cents += shares[a.family_id]; if (expense.status !== 'cancelled') balances[a.family_id].future_cents += a.amount_cents - shares[a.family_id]; });
      }
      const agreements = external.filter(m => m.kind === 'family_accrual');
      const agreementProgress = expense.installment_plan?.kind === 'family_reimbursement' ? {
        count: expense.installment_plan.count,
        accounted_count: agreements.filter(m => m.scope === 'historical').length,
        accounted_cents: agreements.filter(m => m.scope === 'historical').reduce((sum, m) => sum + m.amount_cents, 0),
        future_count: agreements.filter(m => m.scope === 'future').length,
        future_cents: agreements.filter(m => m.scope === 'future').reduce((sum, m) => sum + m.amount_cents, 0)
      } : null;
      return { ...expense, assumed_due_cents: assumedDue, card_progress: cardProgress, agreement_progress: agreementProgress, settlement_basis: agreementProgress ? 'family_agreement' : 'external_commitment', accounted_cents: paid, paid_cents: paid, pending_cents: pending };
    });
    transfers.forEach(t => { if (!t.voided_at && (!t.paid_on || t.paid_on <= asOf)) { balances[t.from_id].sent_cents += t.amount_cents; balances[t.to_id].received_cents += t.amount_cents; } });
    Object.values(balances).forEach(b => { b.balance_cents = b.paid_cents + b.sent_cents - b.received_cents - b.share_paid_cents; b.accounted_cents = b.paid_cents; b.share_accounted_cents = b.share_paid_cents; });
    summary.accounted_cents = summary.paid_cents;
    if (Object.values(balances).reduce((sum, b) => sum + b.balance_cents, 0) !== 0) throw error('Os saldos precisam ser conferidos antes de continuar.', 500);
    const settlements = [];
    if (!summary.unverified_count) {
      const creditors = Object.values(balances).filter(b => b.balance_cents > 0).map(b => ({ id: b.family_id, amount: b.balance_cents })).sort((a, b) => b.amount - a.amount || a.id.localeCompare(b.id));
      const debtors = Object.values(balances).filter(b => b.balance_cents < 0).map(b => ({ id: b.family_id, amount: -b.balance_cents })).sort((a, b) => b.amount - a.amount || a.id.localeCompare(b.id));
      let ci = 0, di = 0;
      while (ci < creditors.length && di < debtors.length) {
        const c = creditors[ci], d = debtors[di], amount = Math.min(c.amount, d.amount);
        settlements.push({ from_id: d.id, to_id: c.id, from: balances[d.id].name, to: balances[c.id].name, amount_cents: amount });
        c.amount -= amount; d.amount -= amount;
        if (!c.amount) ci++; if (!d.amount) di++;
      }
    } else warnings.push(`${summary.unverified_count} despesas importadas ainda em conferência. Os saldos e os compromissos confirmados representam somente lançamentos já revisados.`);
    const cardInstallments = expenses.filter(e => e.status !== 'cancelled' && e.payment_status !== 'on_site').flatMap(e => (e.installment_plan?.items || []).map(item => ({ ...item, expense_id: e.id, title: e.title, count: e.installment_plan.count, kind: e.installment_plan.kind, confirmed: e.installment_plan.confirmed && e.verified, payer_family_id: e.installment_plan.payer_family_id, family_id: e.installment_plan.payer_family_id, family_name: balances[e.installment_plan.payer_family_id]?.name || 'Titular a confirmar' })));
    const reimbursementInstallments = expenses.filter(e => e.status !== 'cancelled').flatMap(e => (e.reimbursement_plans || []).flatMap(plan => (plan.items || []).map(item => ({
      ...item, expense_id: e.id, title: e.title, plan_id: plan.id || `${plan.from_family_id}-${plan.to_family_id}`,
      from_family_id: plan.from_family_id, to_family_id: plan.to_family_id,
      from_name: balances[plan.from_family_id]?.name || 'Família a confirmar',
      to_name: balances[plan.to_family_id]?.name || 'Família a confirmar',
      count: plan.count, confirmed: Boolean(plan.confirmed && e.verified)
    }))));
    const unclearPayments = expenses.filter(e => e.status !== 'cancelled' && e.payment_status === 'unknown');
    summary.unknown_payment_count = unclearPayments.length;
    summary.unknown_payment_cents = unclearPayments.reduce((sum, e) => sum + e.total_cents, 0);
    const questions = [...(settings.questions || [])].filter(q => {
      if (q.id === 'payment-la-vista') return expenses.some(e => e.id === q.expense_id && e.payment_status === 'unknown');
      if (q.action === 'edit-transfer' && q.transfer_id) return transfers.some(t => t.id === q.transfer_id && !t.voided_at && !t.paid_on);
      return true;
    });
    const reconciliation = window.jp27Reconciliation.build({ families, expenses, transfers,
      monthly_cashflow: cashflow.monthly_cashflow || [], unscheduled_cashflow: cashflow.unscheduled_cashflow || [], as_of: asOf,
      period_basis: periodBasis, settlement_month: settlementMonth });
    reconciliation.months.forEach(month => { month.settlement_due_on = window.jp27Cashflow.settlementDue(month.month); });
    const scheduleConflicts = expenses.filter(expense => expense.status !== 'cancelled' && expense.schedule_check?.matches === false)
      .map(expense => ({ expense_id: expense.id, title: expense.title, months: expense.schedule_check.months }));
    return { as_of: asOf, period_basis: periodBasis, settlement_month: settlementMonth, settlement_cutoff: settlementCutoff, version: value.version, families, balances: Object.values(balances), summary, expenses, transfers, settlements, reconciliation, schedule_conflicts: scheduleConflicts,
      legacy: settings.legacy || null, audit: data.audit || [], warnings, review_items: settings.review_items || [],
      receipts: settings.receipts || [], planning_rule: settings.planning_rule || null, credit_card_schedule: settings.credit_card_schedule || [], card_installments: cardInstallments,
      reimbursement_installments: reimbursementInstallments, questions, ...cashflow };
  }
  window.jp27Model = Object.freeze({ dashboard, allocate });
})();
