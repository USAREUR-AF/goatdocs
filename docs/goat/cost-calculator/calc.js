{
const D = JSON.parse(document.getElementById('calc-data').textContent);
const KEY = 'goatCostCalcPublic1';
const SKEY = 'goatCostCalcPublicScale1';
const $ = id => document.getElementById(id);
const usd = v => '$' + Math.round(v).toLocaleString('en-US');
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const clone = o => JSON.parse(JSON.stringify(o));
function fresh(p) {
  const pr = D.presets[p || 'site'];
  const sel = {}; D.slots.forEach(s => sel[s.k] = s.choices[0]);
  const tog = {}; D.toggles.forEach(t => tog[t.k] = t.on);
  return { preset: p || 'site', envs: pr.envs, nets: clone(pr.nets), sel, tog, spares: 10, dev: false, q: {} };
}
let S;
try { S = JSON.parse(localStorage.getItem(KEY)) || fresh('site'); } catch (e) { S = fresh('site'); }
if (!S.sel || !S.nets) S = fresh('site');
D.slots.forEach(s => { if (!s.choices.includes(S.sel[s.k])) S.sel[s.k] = s.choices[0]; });
if (!S.q) S.q = {};
const QF = {}; D.quotes.forEach(q => QF[q.id] = q.f);
const price = (id, f) => { const it = D.items[id]; if (QF[id] === f && +S.q[id] > 0) return +S.q[id]; return it.quote ? 0 : it[f]; };
function dtoCost(gb) { let c = 0, left = gb; for (const [size, rate] of D.dtoTiers) { const take = size === null ? left : Math.min(left, size); c += take * rate; left -= take; if (left <= 0) break; } return c; }
function save() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }

function envLines() {
  const off = new Set(); D.toggles.forEach(t => { if (!S.tog[t.k]) t.items.forEach(i => off.add(i)); });
  const L = D.slots.map(s => [S.sel[s.k], s.qty]).concat(D.fixed.filter(f => !off.has(f[0])));
  D.toggles.forEach(t => { if (S.tog[t.k] && t.k !== 'standin') t.items.forEach(i => L.push([i, 1])); });
  return L;
}
function netMo(n) {
  const t = D.tiers.find(x => x.id === n.tier);
  return n.relays * (t.per + D.support.relay_extra) + D.support.health + n.bn * D.support.boundary + dtoCost(n.tb * 1024);
}
function calc() {
  const L = envLines(), e = Math.max(1, S.envs | 0);
  let comp = 0, gear = 0, links = 0, linkMo = 0, subMo = 0;
  L.forEach(([id, q]) => { const it = D.items[id];
    const o = price(id, 'one'), m = price(id, 'mo');
    if (it.g === 'Computers') comp += o * q; else if (it.g === 'Links') { links += o * q; linkMo += m * q; }
    else { gear += o * q; subMo += m * q; } });
  const spare = 1 + S.spares / 100;
  const cloud = S.nets.reduce((a, n) => a + netMo(n), 0) + (S.dev ? D.dev : 0);
  const one = (comp + gear + links) * e * spare, mo = (linkMo + subMo) * e + cloud;
  return { L, e, one, mo, tco: one + D.horizon * mo,
    parts: [['Computers, one-time', comp * e * spare, ''], ['Network gear, one-time', gear * e * spare, ''], ['Link equipment, one-time', links * e * spare, ''],
            ['Links, 36 months', linkMo * e * D.horizon, 'l'], ['Firewall subscriptions, 36 months', subMo * e * D.horizon, 'l'], ['Cloud, 36 months', cloud * D.horizon, 'c']] };
}
function renderInputs() {
  document.querySelectorAll('.presets button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === S.preset));
  $('envs').value = S.envs; $('spares').value = S.spares;
  $('slots').innerHTML = D.slots.map(s => '<label class="row"><span>' + esc(s.label) + (s.qty > 1 ? ' (×' + esc(s.qty) + ')' : '') + '</span><select data-slot="' + esc(s.k) + '">' +
    s.choices.map(c => { const it = D.items[c]; return '<option value="' + esc(c) + '"' + (S.sel[s.k] === c ? ' selected' : '') + '>' + esc(it.short) + ' · ' + (it.one ? usd(it.one) : usd(it.mo) + '/mo') + '</option>'; }).join('') +
    '</select></label>').join('');
  $('toggles').innerHTML = D.toggles.map(t => '<label class="chk"><input type="checkbox" data-tog="' + esc(t.k) + '"' + (S.tog[t.k] ? ' checked' : '') + '> ' + esc(t.label) + '</label>').join('');
  $('quotes').innerHTML = D.quotes.map(q => '<label class="row"><span>' + esc(q.label) + '</span><input type="number" min="0" step="1" data-q="' + esc(q.id) + '" value="' + esc(S.q[q.id] || '') + '" placeholder="0"></label>').join('');
  $('nets').innerHTML = S.nets.map((n, i) => '<div class="net"><div class="hd"><input type="text" aria-label="Goatnet name" data-n="' + i + '" data-f="name" value="' + esc(n.name) + '">' +
    '<button class="ghost" data-del="' + i + '" aria-label="Remove ' + esc(n.name) + '">Remove</button></div><div class="grid">' +
    '<label>Relay class<select data-n="' + i + '" data-f="tier">' + D.tiers.map(t => '<option value="' + esc(t.id) + '"' + (t.id === n.tier ? ' selected' : '') + '>' + esc(t.short) + ' · ' + usd(t.per) + '</option>').join('') + '</select></label>' +
    '<label>Relays<input type="number" min="1" max="12" step="1" data-n="' + i + '" data-f="relays" value="' + esc(n.relays) + '"></label>' +
    '<label>Boundary hosts<input type="number" min="0" max="10" step="1" data-n="' + i + '" data-f="bn" value="' + esc(n.bn) + '"></label>' +
    '<label>Data out, TB/month<input type="number" min="0" max="100" step="0.1" data-n="' + i + '" data-f="tb" value="' + esc(n.tb) + '"></label>' +
    '</div><p class="small">' + usd(netMo(n)) + ' a month</p></div>').join('');
}
function renderOut() {
  const r = calc();
  $('r1').textContent = usd(r.one); $('r2').textContent = usd(r.mo) + '/mo'; $('r3').textContent = usd(r.tco);
  const max = Math.max(...r.parts.map(p => p[1]), 1);
  $('bars').innerHTML = r.parts.map(p => '<div class="bar ' + esc(p[2]) + '"><div class="lab"><span>' + esc(p[0]) + '</span><b>' + usd(p[1]) + '</b></div><div class="tr"><div class="fl" style="width:' + (100 * p[1] / max).toFixed(1) + '%"></div></div></div>').join('');
  const q = [...new Set(r.L.filter(([id]) => D.items[id].quote && !(+S.q[id])).map(([id]) => D.items[id].name))];
  const a = [...new Set(r.L.filter(([id]) => D.items[id].approx && !(+S.q[id])).map(([id]) => D.items[id].name))];
  $('qnote').textContent = (q.length ? 'Counted as $0, quote needed: ' + q.join('; ') + '. ' : '') + (a.length ? 'Approximate: ' + a.join('; ') + '.' : '');
  const agg = new Map();
  r.L.forEach(([id, qq]) => { const it = D.items[id], e = agg.get(id) || { it, q: 0 }; e.q += qq * r.e; agg.set(id, e); });
  let rows = [...agg.entries()].map(([id, { it, q }]) => { const o = price(id, 'one'), m = price(id, 'mo'), pending = it.quote && !(+S.q[id]), approx = it.approx && !(+S.q[id]);
    return '<tr><td>' + esc(it.name) + '</td><td class="num">' + esc(q) + '</td><td class="num">' + (pending ? '<span class="qn">quote needed</span>' : o ? usd(o) + (approx ? ' <span class="qn ap">approx.</span>' : '') : '') + '</td><td class="num">' + (o ? usd(o * q) : '') + '</td><td class="num">' + (m ? usd(m * q) + '/mo' + (approx ? ' <span class="qn ap">approx.</span>' : '') : '') + '</td></tr>'; });
  S.nets.forEach(n => rows.push('<tr><td>Cloud: ' + esc(n.name) + ' (' + esc(n.relays) + ' relays, ' + esc(n.bn) + ' boundary, ' + esc(n.tb) + ' TB out)</td><td class="num">1</td><td></td><td></td><td class="num">' + usd(netMo(n)) + '/mo</td></tr>'));
  if (S.dev) rows.push('<tr><td>Cloud: development hosts as running on 7 Dec</td><td class="num">1</td><td></td><td></td><td class="num">' + usd(D.dev) + '/mo</td></tr>');
  rows.push('<tr class="tot"><td>Spares (' + esc(S.spares) + '% of hardware)</td><td></td><td></td><td class="num">' + usd(r.one - r.one / (1 + S.spares / 100)) + '</td><td></td></tr>');
  $('bom').innerHTML = '<thead><tr><th>Item</th><th class="num">Qty</th><th class="num">Unit</th><th class="num">One-time</th><th class="num">Monthly</th></tr></thead><tbody>' + rows.join('') + '</tbody>';
  est();
  document.querySelectorAll('.net .small').forEach((p, i) => { if (S.nets[i]) p.textContent = usd(netMo(S.nets[i])) + ' a month'; });
  save();
}
function est() {
  const r = calc(), L = [];
  L.push('goat cost estimate, prices checked ' + D.checked);
  L.push(r.e + ' environment' + (r.e > 1 ? 's' : '') + ', ' + S.nets.length + ' goatnet' + (S.nets.length === 1 ? '' : 's') + ' in the cloud, ' + S.spares + '% spares');
  L.push('One-time: ' + usd(r.one)); L.push('Monthly: ' + usd(r.mo)); L.push('3-year total: ' + usd(r.tco)); L.push('');
  r.parts.forEach(p => L.push(p[0] + ': ' + usd(p[1])));
  L.push(''); L.push('Each environment:');
  const seen = new Map(); r.L.forEach(([id, q]) => seen.set(id, (seen.get(id) || 0) + q));
  seen.forEach((q, id) => { const it = D.items[id], o = price(id, 'one'), m = price(id, 'mo');
    L.push('  ' + q + ' x ' + it.name + ': ' + (it.quote && !(+S.q[id]) ? 'your price, not entered' : (o ? usd(o) : '') + (o && m ? ' + ' : '') + (m ? usd(m) + '/mo' : ''))); });
  L.push(''); L.push('Cloud relays:');
  S.nets.forEach(n => { const t = D.tiers.find(x => x.id === n.tier); L.push('  ' + n.name + ': ' + n.relays + ' x ' + t.type + ', ' + n.bn + ' boundary host(s), ' + n.tb + ' TB out a month: ' + usd(netMo(n)) + '/mo'); });
  $('esttext').value = L.join('\n');
}
function all() { renderInputs(); renderOut(); }
document.querySelector('.presets').addEventListener('click', e => { const b = e.target.closest('button[data-p]'); if (!b) return; const keep = { sel: S.sel, tog: S.tog, spares: S.spares, dev: S.dev, q: S.q }; S = Object.assign(fresh(b.dataset.p), keep); all(); });
$('envs').addEventListener('input', e => { S.envs = Math.max(1, Math.min(20, +e.target.value || 1)); S.preset = ''; renderOut(); renderInputsPresetOnly(); });
$('spares').addEventListener('input', e => { S.spares = Math.max(0, Math.min(100, +e.target.value || 0)); renderOut(); });
function renderInputsPresetOnly() { document.querySelectorAll('.presets button').forEach(b => b.setAttribute('aria-pressed', b.dataset.p === S.preset)); }
$('slots').addEventListener('change', e => { const k = e.target.dataset.slot; if (k) { S.sel[k] = e.target.value; renderOut(); } });
$('toggles').addEventListener('change', e => { const k = e.target.dataset.tog; if (k) { S.tog[k] = e.target.checked; renderOut(); } });
$('nets').addEventListener('input', e => { const t = e.target, i = t.dataset.n, f = t.dataset.f; if (i === undefined) return;
  const n = S.nets[+i]; if (f === 'name' || f === 'tier') n[f] = t.value; else n[f] = Math.max(+t.min || 0, +t.value || 0);
  S.preset = ''; renderInputsPresetOnly(); renderOut(); });
$('nets').addEventListener('click', e => { const b = e.target.closest('button[data-del]'); if (!b) return; S.nets.splice(+b.dataset.del, 1); S.preset = ''; all(); });
$('addnet').addEventListener('click', () => { S.nets.push({ name: 'Goatnet ' + (S.nets.length + 1), tier: 'std', relays: 3, bn: 1, tb: 1 }); S.preset = ''; all(); });
$('quotes').addEventListener('input', e => { const id = e.target.dataset.q; if (id) { S.q[id] = Math.max(0, +e.target.value || 0); renderOut(); } });
$('copyest').addEventListener('click', async () => { est(); const t = $('esttext'); try { await navigator.clipboard.writeText(t.value); $('copynote').textContent = 'Copied.'; } catch (e) { t.focus(); t.select(); $('copynote').textContent = 'Selected: press Ctrl+C or Cmd+C to copy.'; } });
$('reset').addEventListener('click', () => { S = fresh('site'); all(); });
all();

// Cloud relays at scale
const SIN = [['P','Producers',1,100000,1],['C','Consumers',1,100000,1],['r','Messages a second per producer',0,100000,0.1],['s','Bytes per message',1,10000000,1],
  ['f','Share of producers each consumer receives, %',0,100,1],['h','Share of traffic relayed, %',0,100,1],['k','Peak as a multiple of the average',1,20,0.1],
  ['R','Relay regions',1,20,1],['m','Minimum relays per region',1,10,1],['u','Planned load per relay, % of measured',10,100,5]];
let SC;
try { SC = JSON.parse(localStorage.getItem(SKEY)) || clone(D.scaleDef); } catch (e) { SC = clone(D.scaleDef); }
if (!D.cap[SC.cls]) SC.cls = D.scaleDef.cls;
const n0 = v => v.toLocaleString('en-US', { maximumFractionDigits: 1 });
function scaleCalc(i) {
  const ing = i.P * i.r * i.s * 8 / 1e6, dlv = ing * i.C * i.f / 100, rel = dlv * i.h / 100, gb = rel * D.gbpm, dto = dtoCost(gb);
  const peak = rel * i.k, cap = D.cap[i.cls].mbps * i.u / 100, need = peak > 0 ? Math.ceil(peak / cap) : 0;
  const per = Math.max(i.m, need ? Math.ceil(need / i.R) : 0), relays = per * i.R, tier = D.cap[i.cls].tier;
  const comp = relays * (D.tierPer[tier] + D.support.relay_extra) + D.support.health;
  return { ing, dlv, rel, gb, dto, peak, cap, need, per, relays, comp, total: dto + comp, tier };
}
function renderScaleInputs() {
  $('sin').innerHTML = SIN.map(([k, l, mn, mx, st]) => '<label>' + esc(l) + '<input type="number" data-s="' + k + '" min="' + mn + '" max="' + mx + '" step="' + st + '" value="' + esc(SC[k]) + '"></label>').join('') +
    '<label>Relay instance<select data-s="cls">' + Object.keys(D.cap).map(c => '<option value="' + esc(c) + '"' + (c === SC.cls ? ' selected' : '') + '>' + esc(c) + ' · measured ' + esc(D.cap[c].mbps) + ' Mbps</option>').join('') + '</select></label>';
}
function renderScale() {
  const x = scaleCalc(SC), c = D.cap[SC.cls];
  $('s1').textContent = usd(x.dto) + '/mo'; $('s2').textContent = x.relays + ' × ' + SC.cls; $('s3').textContent = usd(x.total) + '/mo';
  const rows = [
    ['1. Ingress', SC.P + ' producers × ' + n0(SC.r) + ' msg/s × ' + n0(SC.s) + ' bytes × 8', n0(x.ing) + ' Mbps'],
    ['2. Delivered', 'ingress × ' + SC.C + ' consumers × ' + SC.f + '%', n0(x.dlv) + ' Mbps'],
    ['3. Relayed, average', 'delivered × ' + SC.h + '% relayed', n0(x.rel) + ' Mbps'],
    ['4. Data out a month', 'relayed × ' + D.gbpm + ' GB per Mbps-month', Math.round(x.gb).toLocaleString('en-US') + ' GB'],
    ['5. Data out cost', 'AWS tiers: $0.09/GB to 10 TB, $0.085 to 50 TB, $0.07 to 150 TB, $0.05 beyond', usd(x.dto) + '/mo'],
    ['6. Relayed, peak', 'average × ' + n0(SC.k), n0(x.peak) + ' Mbps'],
    ['7. Planned capacity per relay', SC.cls + ' measured ' + c.mbps + ' Mbps × ' + SC.u + '%', n0(x.cap) + ' Mbps'],
    ['8. Relays', 'max(' + SC.m + ' per region, ⌈peak ÷ capacity⌉ = ' + x.need + ' spread over ' + SC.R + ' regions)', x.per + ' per region, ' + x.relays + ' in all'],
    ['9. Relay hosts cost', x.relays + ' × (' + usd(D.tierPer[x.tier]) + ' + ' + usd(D.support.relay_extra) + ' disk and address) + ' + usd(D.support.health) + ' relay health host', usd(x.comp) + '/mo'],
    ['10. Cloud per month', 'data out + relay hosts', usd(x.total) + '/mo']];
  $('ssteps').innerHTML = rows.map(r => '<tr><td>' + esc(r[0]) + '</td><td>' + esc(r[1]) + '</td><td class="num">' + esc(r[2]) + '</td></tr>').join('');
  try { localStorage.setItem(SKEY, JSON.stringify(SC)); } catch (e) {}
}
$('sin').addEventListener('input', e => { const k = e.target.dataset.s; if (!k) return; SC[k] = k === 'cls' ? e.target.value : Math.max(+e.target.min || 0, +e.target.value || 0); if (k !== 'cls' && ['P','C','R','m'].includes(k)) SC[k] = Math.max(1, Math.round(SC[k])); renderScale(); });
$('sadd').addEventListener('click', () => { const x = scaleCalc(SC);
  S.nets.push({ name: 'Scaled goatnet (' + SC.P + ' producers, ' + SC.C + ' consumers)', tier: x.tier, relays: x.relays, bn: 0, tb: Math.round(x.gb / 1024 * 10) / 10 });
  S.preset = ''; all(); est(); $('saddnote').textContent = 'Added under Cloud relays, per goatnet: ' + x.relays + ' relays and ' + n0(x.gb / 1024) + ' TB of data out a month.'; });
renderScaleInputs(); renderScale();
}
