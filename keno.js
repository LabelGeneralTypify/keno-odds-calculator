// Exact keno odds in the browser. Same math as keno_odds/core.py.
// Counts use BigInt, so C(80, 20) = 3535316142212174320 stays exact.

export function comb(n, k) {
  n = BigInt(n); k = BigInt(k);
  if (k < 0n || k > n) return 0n;
  if (k > n - k) k = n - k;
  let r = 1n;
  for (let i = 1n; i <= k; i++) r = (r * (n - k + i)) / i;
  return r;
}

function gcd(a, b) { while (b) [a, b] = [b, a % b]; return a < 0n ? -a : a; }

// Exact probability as {num, den} (reduced) plus a float for display.
export function hitProbability(spots, hits, pool = 80, drawn = 20) {
  if (!(drawn > 0 && drawn <= pool)) throw new RangeError(`drawn must be 1..${pool}`);
  if (!(spots > 0 && spots <= pool)) throw new RangeError(`spots must be 1..${pool}`);
  const num0 = comb(spots, hits) * comb(pool - spots, drawn - hits);
  const den0 = comb(pool, drawn);
  if (num0 === 0n) return { num: 0n, den: 1n, p: 0 };
  const g = gcd(num0, den0);
  const num = num0 / g, den = den0 / g;
  return { num, den, p: toFloat(num, den) };
}

function toFloat(num, den) {
  const SCALE = 10n ** 30n;
  return Number((num * SCALE) / den) / 1e30;
}

export function distribution(spots, pool = 80, drawn = 20) {
  const out = [];
  for (let h = 0; h <= spots; h++) out.push({ hits: h, ...hitProbability(spots, h, pool, drawn) });
  return out;
}

// pays: {catches: total returned per 1 staked}. Missing catches pay 0.
export function paytableReturn(spots, pays, pool = 80, drawn = 20) {
  for (const k of Object.keys(pays)) {
    const h = Number(k);
    if (!Number.isInteger(h) || h < 0 || h > spots) throw new RangeError(`${k} catches on a ${spots}-spot ticket`);
  }
  let mean = 0, second = 0, hit = 0;
  for (const { hits, p } of distribution(spots, pool, drawn)) {
    const pay = Number(pays[hits] ?? 0);
    mean += p * pay;
    second += p * pay * pay;
    if (pay > 0) hit += p;
  }
  return { expectedReturn: mean, houseEdge: 1 - mean, hitFrequency: hit, stdDev: Math.sqrt(Math.max(0, second - mean * mean)) };
}
