import { distribution, paytableReturn } from './keno.js';

const $ = (id) => document.getElementById(id);
const DEFAULT_PAYS = { 4: { 2: 1, 3: 5, 4: 100 } };
let current = { spots: 0, pool: 80, drawn: 20, rows: [] };

const pct = (p) => {
  if (p === 0) return '0%';
  const v = p * 100;
  return (v >= 0.01 ? v.toFixed(4) : v.toPrecision(4)) + '%';
};
const oneIn = (p) => (p ? (1 / p).toLocaleString('en-US', { maximumFractionDigits: 2 }) : 'never');
const group = (n) => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');

function readInt(id) {
  const v = Number($(id).value);
  return Number.isInteger(v) ? v : NaN;
}

function build() {
  const spots = readInt('spots'), pool = readInt('pool'), drawn = readInt('drawn');
  $('err').textContent = '';
  if (!(pool >= 1 && pool <= 200)) return fail('Numbers on board must be a whole number from 1 to 200.');
  if (!(drawn >= 1 && drawn <= pool)) return fail(`Numbers drawn must be a whole number from 1 to ${pool}.`);
  if (!(spots >= 1 && spots <= Math.min(20, pool))) return fail(`Spots must be a whole number from 1 to ${Math.min(20, pool)}.`);

  const keep = current.spots === spots ? readPays() : (DEFAULT_PAYS[spots] || {});
  current = { spots, pool, drawn, rows: distribution(spots, pool, drawn) };
  const body = $('rows');
  body.textContent = '';
  for (const r of current.rows) {
    const tr = document.createElement('tr');
    tr.innerHTML = `<td>${r.hits} of ${spots}</td><td>${pct(r.p)}</td><td>${oneIn(r.p)}</td>` +
      `<td>${group(r.num)} / ${group(r.den)}</td>` +
      `<td><input type="number" min="0" step="any" value="${keep[r.hits] ?? 0}" data-hits="${r.hits}" aria-label="Pays for ${r.hits} catches"></td>`;
    body.appendChild(tr);
  }
  $('odds-title').textContent = `Hit odds: ${spots} spots, ${drawn} of ${pool} drawn`;
  update();
}

function readPays() {
  const pays = {};
  for (const el of document.querySelectorAll('#rows input')) {
    const v = Number(el.value);
    if (Number.isFinite(v) && v > 0) pays[el.dataset.hits] = v;
  }
  return pays;
}

function update() {
  const res = paytableReturn(current.spots, readPays(), current.pool, current.drawn);
  $('ret').textContent = pct(res.expectedReturn);
  $('edge').textContent = pct(res.houseEdge);
  $('hit').textContent = res.hitFrequency ? `${pct(res.hitFrequency)} (1 in ${oneIn(res.hitFrequency)})` : '0%';
  $('sd').textContent = res.stdDev.toFixed(4);
}

function fail(msg) {
  $('err').textContent = msg;
}

$('setup').addEventListener('submit', (e) => { e.preventDefault(); build(); });
$('rows').addEventListener('input', update);
build();
