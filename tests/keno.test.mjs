import test from 'node:test';
import assert from 'node:assert/strict';
import { comb, hitProbability, distribution, paytableReturn } from '../keno.js';

test('C(80, 20) is exact', () => {
  assert.equal(comb(80, 20), 3535316142212174320n);
});

test('known fractions match the Python package', () => {
  const ten = hitProbability(10, 10);
  assert.equal(`${ten.num}/${ten.den}`, '17/151499090');
  const four = hitProbability(4, 4);
  assert.equal(`${four.num}/${four.den}`, '969/316316');
  const five = hitProbability(5, 5);
  assert.equal(`${five.num}/${five.den}`, '51/79079');
});

test('each distribution sums to 1', () => {
  for (let s = 1; s <= 20; s++) {
    const total = distribution(s).reduce((a, r) => a + r.p, 0);
    assert.ok(Math.abs(total - 1) < 1e-12, `spots ${s}: ${total}`);
  }
});

test('sample paytables give the same return as the CLI', () => {
  const cases = [
    [1, { 1: 3 }, '0.750000'],
    [4, { 2: 1, 3: 5, 4: 100 }, '0.735214'],
    [6, { 3: 1, 4: 6, 5: 60, 6: 1500 }, '0.680263'],
    [10, { 0: 2, 5: 2, 6: 15, 7: 40, 8: 400, 9: 4000, 10: 100000 }, '0.520945'],
  ];
  for (const [spots, pays, want] of cases) {
    assert.equal(paytableReturn(spots, pays).expectedReturn.toFixed(6), want);
  }
});

test('out-of-range paytable row is rejected', () => {
  assert.throws(() => paytableReturn(4, { 5: 10 }), RangeError);
});
