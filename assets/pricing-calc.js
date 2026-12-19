/* فهدة بلانر: محرك حسابات تسعير المبيعات
 * دوال حسابية خالصة بلا واجهة، تستعملها صفحة /pricing/ ويمكن فحصها مستقلة.
 * المصطلحات:
 *  C   رأس مال القطعة: ما دُفع فيها مرة واحدة وتتكرر الاستفادة منها (أصول المشتريات + تكلفة إضافية).
 *  V   التكلفة المتغيرة لكل استخدام: مستهلكات من المشتريات (Vs) + مصاريف نقدية جديدة كل مرة (Vc).
 *  r   احتياطي الصيانة والتلف: نسبة من السعر تُجنَّب لإصلاح القطع أو استبدالها.
 *  net صافي كل استخدام = السعر × (1 − r) − V
 *  الاسترداد = C ÷ net (عدد مرات التأجير التي تعيد رأس مال القطعة)
 */
(function (root) {
  'use strict';
  const r2 = x => Math.round((+x || 0) * 100) / 100;
  const num = v => {
    if (typeof v === 'number') return isFinite(v) ? v : 0;
    const s = String(v == null ? '' : v).trim()
      .replace(/[٠-٩]/g, c => '٠١٢٣٤٥٦٧٨٩'.indexOf(c)).replace(/[۰-۹]/g, c => '۰۱۲۳۴۵۶۷۸۹'.indexOf(c))
      .replace(/[٬،,\s]/g, '').replace(/٫/g, '.');
    const n = Number(s);
    return isFinite(n) ? n : 0;
  };
  const pos = v => Math.max(0, num(v));
  const has = v => v !== undefined && v !== null && v !== '';

  const CITIES = ['بريدة', 'عنيزة', 'الرس', 'البكيرية', 'أخرى في القصيم'];
  const DEF = {
    vat: false, vatRate: 15, roundStep: 5, targetPayback: 5, floorMargin: 40, damagePct: 5, defaultLife: 40,
    eventsPerMonth: 6, deposit: 50, validity: 7, payPct: 0,
    fixed: [], eventCost: [], delivery: CITIES.map(c => ({ city: c, fee: 0 })),
    terms: 'الأسعار بالريال السعودي. يُثبَّت الحجز بدفع العربون وتوقيع العقد. العرض صالح للمدة المذكورة أعلاه.'
  };
  function settings(raw) {
    const s = Object.assign({}, DEF, raw || {});
    ['vatRate', 'roundStep', 'targetPayback', 'floorMargin', 'damagePct', 'defaultLife', 'eventsPerMonth', 'deposit', 'validity', 'payPct'].forEach(k => s[k] = pos(s[k]));
    s.vat = !!s.vat;
    if (!s.roundStep) s.roundStep = 1;
    if (!s.targetPayback) s.targetPayback = DEF.targetPayback;
    if (!s.defaultLife) s.defaultLife = DEF.defaultLife;
    s.damagePct = Math.min(50, s.damagePct); s.payPct = Math.min(20, s.payPct); s.deposit = Math.min(100, s.deposit);
    const list = (a, f) => Array.isArray(a) ? a.filter(x => x && typeof x === 'object').map(f) : [];
    s.fixed = list(s.fixed, x => ({ name: String(x.name || ''), amount: pos(x.amount), per: x.per === 'سنوي' ? 'سنوي' : 'شهري' }));
    s.eventCost = list(s.eventCost, x => ({ name: String(x.name || ''), amount: pos(x.amount) }));
    s.delivery = list(s.delivery, x => ({ city: String(x.city || ''), fee: pos(x.fee) })).filter(x => x.city);
    if (!s.delivery.length) s.delivery = DEF.delivery.map(x => Object.assign({}, x));
    s.terms = String(s.terms == null ? DEF.terms : s.terms);
    return s;
  }
  const fixedMonthly = S => S.fixed.reduce((t, x) => t + (x.per === 'سنوي' ? x.amount / 12 : x.amount), 0);
  const eventCost = S => S.eventCost.reduce((t, x) => t + x.amount, 0);
  const deliveryFee = (S, city) => { const d = S.delivery.find(x => x.city === city); return d ? d.fee : 0; };

  /* تكلفة الوحدة من المشتريات: الإجمالي ÷ العدد، وإن غاب العدد فسعر الوحدة أو الإجمالي */
  function unitCost(p) {
    if (!p) return 0;
    const q = pos(p.qty), t = pos(p.total), u = pos(p.price);
    if (q > 0 && t > 0) return t / q;
    if (u > 0) return u;
    return t;
  }
  const roundUp = (x, step) => { step = step > 0 ? step : 1; return x > 0 ? Math.ceil(x / step - 1e-9) * step : 0; };
  const roundNear = (x, step) => { step = step > 0 ? step : 1; return Math.round(x / step) * step; };

  /* ---------- المنتج ---------- */
  const TYPES = { rent: 'تأجير', sell: 'بيع', service: 'خدمة' };
  function item(it, P, S) {
    const type = TYPES[it.type] ? it.type : 'rent';
    const comps = (Array.isArray(it.comps) ? it.comps : []).filter(c => c && c.pid).map(c => {
      const p = P[c.pid], uc = unitCost(p), q = pos(c.q);
      return { pid: String(c.pid), q, use: c.use === 'consume' ? 'consume' : 'asset', name: p ? p.name : 'بند حُذف من المشتريات', missing: !p, uc, cost: uc * q, owned: p ? pos(p.qty) : 0 };
    });
    const vc = (Array.isArray(it.vc) ? it.vc : []).filter(v => v && (v.name || has(v.amount))).map(v => ({ name: String(v.name || ''), amount: pos(v.amount) }));
    const extra = pos(it.extra);
    const C = comps.filter(c => c.use === 'asset').reduce((t, c) => t + c.cost, 0) + extra;
    const Vs = comps.filter(c => c.use === 'consume').reduce((t, c) => t + c.cost, 0);
    const Vc = vc.reduce((t, v) => t + v.amount, 0);
    const V = Vs + Vc;
    const rPct = has(it.reserve) ? Math.min(50, pos(it.reserve)) : (type === 'rent' && C > 0 ? S.damagePct : 0);
    const r = rPct / 100;
    const L = Math.max(1, pos(it.life) || S.defaultLife);
    const price = pos(it.price);
    const net = price * (1 - r) - V;
    const payback = C > 0 && net > 0 ? C / net : null;
    const margin = price > 0 ? net / price : 0;
    const dep = C > 0 ? C / L : 0;
    const econ = net - dep;                      // الربح الاقتصادي لكل استخدام بعد استهلاك القطعة
    const life = C > 0 ? L * net - C : null;     // ربح العمر الافتراضي كاملًا
    const pctOfCost = C > 0 ? price / C : null;
    const markup = V > 0 ? (price - V) / V : null;
    const floor = (V) / (1 - r);                 // أقل سعر لا يخسر في كل استخدام
    const assets = comps.filter(c => c.use === 'asset' && c.q > 0 && !c.missing);
    let stock = null;
    if (pos(it.stock) > 0) stock = Math.floor(pos(it.stock));
    else if (type !== 'sell' && assets.length) stock = Math.min.apply(null, assets.map(c => Math.floor(c.owned / c.q + 1e-9)));
    let status = 'ok';
    if (price <= 0) status = 'unpriced';
    else if (net <= 0) status = 'loss';
    else if (C > 0) status = payback <= S.targetPayback + 1e-9 ? 'great' : payback <= Math.max(12, S.targetPayback * 2) ? 'ok' : 'slow';
    else status = margin * 100 >= S.floorMargin - 1e-9 ? 'great' : 'low';
    const lo = pos(it.market && it.market.lo), hi = pos(it.market && it.market.hi);
    let market = '';
    if (price > 0 && (lo || hi)) market = lo && price < lo ? 'below' : hi && price > hi ? 'above' : 'within';
    return { id: it.id, name: String(it.name || ''), cat: String(it.cat || 'أخرى'), unit: String(it.unit || ''), type, comps, vc, extra, C, Vs, Vc, V, r, rPct, L, price, net, payback, margin, dep, econ, life, pctOfCost, markup, floor, stock, status, market, lo, hi, active: it.active !== false, missing: comps.some(c => c.missing) };
  }
  const suggest = {
    payback: (c, N) => c.C > 0 && N > 0 ? (c.C / N + c.V) / (1 - c.r) : null,
    pct: (c, p) => c.C > 0 && p > 0 ? c.C * p : null,
    margin: (c, g) => { const k = 1 - c.r - g; const base = c.V + c.dep; return k > 0.04 && base > 0 ? base / k : null; },
    markup: (c, m) => c.V > 0 ? c.V * (1 + m) : null
  };

  /* ---------- البكج ---------- */
  function pkg(pk, I, S) {
    const lines = (Array.isArray(pk.lines) ? pk.lines : []).filter(l => l && l.iid).map(l => {
      const c = I[l.iid], q = pos(l.q) || 1;
      return { iid: String(l.iid), q, c, missing: !c, name: c ? c.name : 'منتج محذوف', list: c ? c.price * q : 0, C: c ? c.C * q : 0, V: c ? c.V * q : 0, Vs: c ? c.Vs * q : 0, Vc: c ? c.Vc * q : 0, dep: c ? c.dep * q : 0, res: c ? c.price * c.r * q : 0 };
    });
    const sum = k => lines.reduce((t, l) => t + l[k], 0);
    const list = sum('list'), C = sum('C'), V = sum('V'), Vs = sum('Vs'), Vc = sum('Vc'), dep = sum('dep'), res = sum('res');
    const rEff = list > 0 ? res / list : 0;
    const E = pk.noEvent ? 0 : eventCost(S);
    const price = pos(pk.price);
    const net = price * (1 - rEff) - V - E;
    const saving = list - price, savingPct = list > 0 ? saving / list : 0;
    const margin = price > 0 ? net / price : 0;
    const payback = C > 0 && net > 0 ? C / net : null;
    const floor = (V + E) / (1 - rEff);
    let status = 'ok';
    if (price <= 0) status = 'unpriced';
    else if (net <= 0) status = 'loss';
    else if (margin * 100 < S.floorMargin - 1e-9) status = 'low';
    else status = C > 0 && payback > Math.max(12, S.targetPayback * 2) ? 'slow' : 'great';
    return { id: pk.id, name: String(pk.name || ''), lines, list, C, V, Vs, Vc, dep, res, rEff, E, price, net, saving, savingPct, margin, payback, floor, status, featured: !!pk.featured, active: pk.active !== false, missing: lines.some(l => l.missing) };
  }
  const pkgSuggest = {
    disc: (k, d) => k.list > 0 ? k.list * (1 - d) : null,
    margin: (k, g) => { const den = 1 - k.rEff - g; const base = k.V + k.E + k.dep; return den > 0.04 && base > 0 ? base / den : null; },
    payback: (k, N) => k.C > 0 && N > 0 ? (k.C / N + k.V + k.E) / (1 - k.rEff) : null
  };

  /* ---------- العروض والخصومات ---------- */
  function offerLive(o, day) {
    if (!o || o.active === false) return false;
    if (o.from && day < o.from) return false;
    if (o.to && day > o.to) return false;
    return true;
  }
  function lineEligible(o, l) {
    const sc = o.scope || 'all';
    if (sc === 'all') return true;
    const t = Array.isArray(o.targets) ? o.targets.map(String) : [];
    if (sc === 'items') return l.k === 'i' && t.indexOf(String(l.ref)) >= 0;
    if (sc === 'packages') return l.k === 'p' && (!t.length || t.indexOf(String(l.ref)) >= 0);
    if (sc === 'cats') return l.k === 'i' && l.cat && t.indexOf(l.cat) >= 0;
    return false;
  }
  function offerDiscount(o, lines, sub) {
    if (!o) return { amount: 0, eligible: 0, ok: false, why: '' };
    const eligible = lines.filter(l => lineEligible(o, l)).reduce((t, l) => t + l.total, 0);
    if (pos(o.minOrder) > 0 && sub < pos(o.minOrder)) return { amount: 0, eligible, ok: false, why: 'min' };
    if (eligible <= 0) return { amount: 0, eligible, ok: false, why: 'none' };
    const v = pos(o.value);
    const amount = o.type === 'fixed' ? Math.min(v, eligible) : eligible * Math.min(100, v) / 100;
    return { amount, eligible, ok: amount > 0, why: '' };
  }

  /* ---------- عرض السعر ---------- */
  function quote(q, I, K, O, S) {
    const lines = (Array.isArray(q.lines) ? q.lines : []).filter(l => l && (l.k === 'c' || l.ref)).map(l => {
      const qty = pos(l.q) || 1;
      if (l.k === 'p') {
        const k = K[l.ref], unit = has(l.unit) ? pos(l.unit) : (k ? k.price : 0);
        return { k: 'p', ref: String(l.ref), name: k ? k.name : (l.name || 'بكج محذوف'), q: qty, unit, std: k ? k.price : unit, total: unit * qty, missing: !k, list: k ? k.list * qty : 0,
          V: k ? k.V * qty : 0, Vs: k ? k.Vs * qty : 0, Vc: k ? k.Vc * qty : 0, C: k ? k.C * qty : 0, dep: k ? k.dep * qty : 0, r: k ? k.rEff : 0, floor: k ? (k.V) / (1 - k.rEff) : 0 };
      }
      if (l.k === 'c') {
        const unit = pos(l.unit), cost = pos(l.cost);
        return { k: 'c', ref: '', name: String(l.name || 'بند إضافي'), q: qty, unit, std: unit, total: unit * qty, missing: false, list: unit * qty, V: cost * qty, Vs: 0, Vc: cost * qty, C: 0, dep: 0, r: 0, floor: cost };
      }
      const c = I[l.ref], unit = has(l.unit) ? pos(l.unit) : (c ? c.price : 0);
      return { k: 'i', ref: String(l.ref), cat: c ? c.cat : '', name: c ? c.name : (l.name || 'منتج محذوف'), q: qty, unit, std: c ? c.price : unit, total: unit * qty, missing: !c, list: c ? c.price * qty : 0,
        V: c ? c.V * qty : 0, Vs: c ? c.Vs * qty : 0, Vc: c ? c.Vc * qty : 0, C: c ? c.C * qty : 0, dep: c ? c.dep * qty : 0, r: c ? c.r : 0, floor: c ? c.floor : 0 };
    });
    const sub = lines.reduce((t, l) => t + l.total, 0);
    const offer = q.offerId ? O[q.offerId] : null;
    const od = offerDiscount(offer, lines, sub);
    const afterOffer = sub - od.amount;
    const mv = pos(q.mdVal);
    const md = q.mdType === 'pct' ? afterOffer * Math.min(100, mv) / 100 : Math.min(mv, afterOffer);
    const disc = od.amount + md;
    const after = Math.max(0, sub - disc);
    const delivery = pos(q.delivery);
    const fees = (Array.isArray(q.fees) ? q.fees : []).filter(f => f && (f.name || has(f.amount))).map(f => ({ name: String(f.name || 'رسوم'), amount: pos(f.amount) }));
    const feesT = fees.reduce((t, f) => t + f.amount, 0);
    const base = after + delivery + feesT;
    const vat = S.vat ? base * S.vatRate / 100 : 0;
    const total = base + vat;
    const depPct = has(q.depPct) ? Math.min(100, pos(q.depPct)) : S.deposit;
    const deposit = has(q.paid) ? Math.min(total, pos(q.paid)) : roundUp(total * depPct / 100, 1);
    const insurance = pos(q.insurance);
    // داخلي للملاك
    const scale = sub > 0 ? after / sub : 0;
    const res = lines.reduce((t, l) => t + l.total * l.r, 0) * scale;
    const V = lines.reduce((t, l) => t + l.V, 0), Vs = lines.reduce((t, l) => t + l.Vs, 0), Vc = V - Vs;
    const extraCost = pos(q.extraCost);
    const E = (q.noEvent ? 0 : eventCost(S)) + extraCost;
    const payFee = total * S.payPct / 100;
    const profit = base - V - res - E - payFee;
    const cashBack = profit + Vs;                 // ما يعود لرأس المال: المستهلكات من مخزون مدفوع سلفًا لا تُعد مصروفًا جديدًا
    const C = lines.reduce((t, l) => t + l.C, 0), dep = lines.reduce((t, l) => t + l.dep, 0);
    const margin = base > 0 ? profit / base : 0;
    const listT = lines.reduce((t, l) => t + l.list, 0);
    return { lines, sub, offer, od, md, disc, after, delivery, fees, feesT, base, vat, total, depPct, deposit, rest: total - deposit, insurance,
      res, V, Vs, Vc, E, extraCost, payFee, profit, cashBack, C, dep, econ: profit - dep, margin, listT, below: lines.filter(l => l.unit > 0 && l.unit < l.floor - 0.005) };
  }
  /* استهلاك المخزون: كم قطعة من كل منتج يحتاجها العرض (البكجات تُفك لمنتجاتها) */
  function usage(q, K) {
    const u = {};
    (Array.isArray(q.lines) ? q.lines : []).forEach(l => {
      const qty = pos(l.q) || 1;
      if (l.k === 'i' && l.ref) u[l.ref] = (u[l.ref] || 0) + qty;
      if (l.k === 'p' && K[l.ref]) K[l.ref].lines.forEach(x => { u[x.iid] = (u[x.iid] || 0) + x.q * qty; });
    });
    return u;
  }
  const BUSY = ['مؤكد', 'منفّذ'];
  function conflicts(q, all, I, K) {
    if (!q.date) return [];
    const mine = usage(q, K), others = {};
    all.filter(x => x.id !== q.id && x.date === q.date && BUSY.indexOf(x.status) >= 0).forEach(x => {
      const u = usage(x, K); Object.keys(u).forEach(k => others[k] = (others[k] || 0) + u[k]);
    });
    return Object.keys(mine).map(iid => {
      const c = I[iid]; if (!c || c.stock == null) return null;
      const need = mine[iid], taken = others[iid] || 0;
      return need + taken > c.stock ? { iid, name: c.name, need, taken, stock: c.stock, free: Math.max(0, c.stock - taken) } : null;
    }).filter(Boolean);
  }

  /* ---------- التوقع: متى يكتمل استرداد رأس المال ---------- */
  function forecast(o) {
    const capital = pos(o.capital), recovered = pos(o.recovered), events = pos(o.events), avg = pos(o.avgOrder), m = Math.max(-1, Math.min(1, num(o.margin)));
    const fixed = pos(o.fixed), horizon = Math.max(6, Math.min(60, Math.round(pos(o.horizon) || 24)));
    const perEvent = avg * m, monthly = events * perEvent - fixed;
    const left = Math.max(0, capital - recovered);
    const months = left <= 0 ? 0 : monthly > 0 ? left / monthly : null;
    const breakEven = perEvent > 0 ? fixed / perEvent : null;
    const series = [];
    for (let i = 0; i <= horizon; i++) series.push(recovered + monthly * i);
    return { capital, recovered, left, perEvent, monthly, months, breakEven, series, horizon };
  }

  /* ---------- صيغ العربية ---------- */
  const WORDS = { rent: ['تأجير واحد', 'تأجيرين', 'تأجيرات', 'تأجيرًا', 'التأجير'], sell: ['بيعة واحدة', 'بيعتين', 'بيعات', 'بيعة', 'البيعة'], service: ['مرة واحدة', 'مرتين', 'مرات', 'مرة', 'المرة'], event: ['مناسبة واحدة', 'مناسبتين', 'مناسبات', 'مناسبة', 'المناسبة'], month: ['شهر واحد', 'شهرين', 'أشهر', 'شهرًا', 'الشهر'] };
  function plural(n, kind) {
    const w = WORDS[kind] || WORDS.rent; n = Math.round(n);
    if (n === 1) return w[0]; if (n === 2) return w[1];
    if (n >= 3 && n <= 10) return n + ' ' + w[2];
    return n + ' ' + w[3];
  }
  const ORD_M = ['الأول', 'الثاني', 'الثالث', 'الرابع', 'الخامس', 'السادس', 'السابع', 'الثامن', 'التاسع', 'العاشر'];
  const ORD_F = ['الأولى', 'الثانية', 'الثالثة', 'الرابعة', 'الخامسة', 'السادسة', 'السابعة', 'الثامنة', 'التاسعة', 'العاشرة'];
  function ordinal(n, kind) {
    const w = (WORDS[kind] || WORDS.rent)[4], fem = kind === 'sell' || kind === 'service' || kind === 'event';
    n = Math.ceil(n - 1e-9);
    return n >= 1 && n <= 10 ? `${w} ${(fem ? ORD_F : ORD_M)[n - 1]}` : `${w} رقم ${n}`;
  }

  const API = { r2, num, pos, has, CITIES, DEF, settings, fixedMonthly, eventCost, deliveryFee, unitCost, roundUp, roundNear, TYPES, item, suggest, pkg, pkgSuggest, offerLive, lineEligible, offerDiscount, quote, usage, conflicts, BUSY, forecast, plural, ordinal };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.FPC = API;
})(typeof self !== 'undefined' ? self : this);
