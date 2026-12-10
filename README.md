# Keno Odds Calculator

A keno odds calculator gives the exact chance of catching any number of your spots when 20 numbers are drawn from 80, then turns a paytable into an expected return. This repository does both, as a Python package with a `keno-odds` command and as a single static web page.

Feed it a paytable file and it prints the return, the house edge, how often the ticket pays and how much a single bet swings around the average.

![Keno odds calculator: an 80-number board with 20 drawn balls and a marked ticket](assets/banner.webp)

<sub>18+. Gambling involves risk, and keno keeps a house edge whichever numbers you pick. Play only with money you can afford to lose.</sub>

Updated 10 December 2026.

## Formula

A draw takes `d` numbers from a board of `N` without replacement. A ticket with `s` spots catches exactly `h` of them with probability

```
P(h) = C(s, h) × C(N − s, d − h) / C(N, d)
```

That is the [hypergeometric distribution](https://en.wikipedia.org/wiki/Hypergeometric_distribution). `C(n, k)` is the binomial coefficient ([NIST DLMF §26.3](https://dlmf.nist.gov/26.3)). On the standard board `N = 80` and `d = 20`, so the denominator is C(80, 20) = 3,535,316,142,212,174,320 equally likely draws.

The Python package keeps every probability and every return as an exact `fractions.Fraction`, so nothing is rounded until it is printed. The web page counts draws exactly with `BigInt` and switches to floating point only for the paytable sums. Two properties make handy checks, and both are covered by the tests:

| Property | Why it holds |
|---|---|
| The probabilities for one spot count add up to exactly 1 | Every draw catches some number of spots from 0 to `s` |
| The average catch is `s × d / N`, a quarter of your spots on 20-of-80 | Each marked number is drawn with probability 20/80 |

Expected return for a 1-unit bet is the sum of `P(h) × pay(h)` over all catches, where `pay(h)` is the total paid back, stake included. House edge is 1 minus that return.

## Calculator usage

Python 3.8 or newer, no required dependencies:

```bash
git clone https://github.com/LabelGeneralTypify/keno-odds-calculator.git
cd keno-odds-calculator
pip install .            # adds the keno-odds command
pip install ".[yaml]"    # optional: full YAML support through PyYAML
```

Odds for one spot count:

```console
$ keno-odds odds 6
6-spot ticket, 20 of 80 drawn
catch    probability              1 in  exact
    0   16.66017527%              6.00  1711/10270
    1   36.34947331%              2.75  20532/56485
    2   30.83214254%              3.24  97527/316316
    3   12.98195475%              7.70  10266/79079
    4    2.85379178%             35.04  9027/316316
    5    0.30956385%            323.04  1224/395395
    6    0.01289849%          7,752.84  51/395395
```

Other boards work through `--pool` and `--drawn`. On a 20-of-70 game a single spot is caught 2 times in 7 instead of 1 in 4, and a 3-spot catches all three 1 time in 48.02.

```bash
keno-odds odds 3 --pool 70 --drawn 20
```

Without installing, run `python3 -m keno_odds` from the repository folder.

The browser version is `index.html` with `keno.js` and `app.js`. It needs no build step, so GitHub Pages serves it as is, and locally any static server will do (`python3 -m http.server`). It shows the odds table for 1 to 20 spots, takes the paytable as a column of inputs and recalculates as you type.

## Paytable return

A paytable is a short YAML file. Keys under `pays` are catches, values are the total returned for a 1-unit bet. Catches you leave out pay nothing.

```yaml
name: 4-spot sample
spots: 4
pays:
  2: 1
  3: 5
  4: 100
```

`pool` and `drawn` are optional and default to 80 and 20. JSON with the same keys is accepted too. Without PyYAML installed, a built-in reader handles this flat layout.

```console
$ keno-odds return paytables/4-spot.yaml
4-spot sample  (4-spot, 20 of 80)
catch      pays    probability  adds to return
    2         1   21.26354658%        0.212635
    3         5    4.32478913%        0.216239
    4       100    0.30633923%        0.306339
expected return  73.5214%
house edge       26.4786%
hit frequency    25.8947%  (1 in 3.86)
std dev per bet  5.6024
```

The `adds to return` column shows where the money comes from. On this table the rare 4-of-4 prize carries more of the return than the common 2-of-4 refund, even though it lands about once in 326 games.

Hit frequency counts every paying catch, including a 2-of-4 that only gives the stake back. Standard deviation is per 1 staked. A large value relative to the return means results over a few hundred games can sit far from the average.

The same numbers from Python:

```python
from keno_odds import load, paytable_return

t = load("paytables/4-spot.yaml")
r = paytable_return(t.spots, t.pays, t.pool, t.drawn)
print(r.expected_return)        # 58140/79079
print(float(r.house_edge))      # 0.2647858...
```

## Examples

The paytables in `paytables/` are made-up samples for trying the tool. None of them belongs to a real game, so check the paytable printed on the ticket or in the rules of the game you play and type that in.

| File | Spots | Expected return | House edge | Hit frequency |
|---|---|---|---|---|
| `1-spot.yaml` | 1 | 75.0000% | 25.0000% | 25.0000% |
| `4-spot.yaml` | 4 | 73.5214% | 26.4786% | 25.8947% |
| `6-spot.yaml` | 6 | 68.0263% | 31.9737% | 16.1582% |
| `10-spot.yaml` | 10 | 52.0945% | 47.9055% | 11.0451% |
| `fair-1-spot.json` | 1 | 100.0000% | 0.0000% | 25.0000% |

`fair-1-spot.json` pays 4 for 1 on a single spot that is caught a quarter of the time, which is exactly break-even and serves as a sanity check. The 10-spot sample also pays 2 for catching none of ten. That row alone adds 0.0916 to the return, because 0 of 10 happens 4.58% of the time.

`examples/break_even.py` answers a common question: how big would the top prize need to be for the sample 4-spot to stop losing on average?

```console
$ PYTHONPATH=. python3 examples/break_even.py
return now: 73.5214%
4 of 4 must pay 186.44 for 1 to reach 100%
exact value: 180656/969
```

For a full printed chart of every catch from 1 to 10 spots, with a CSV download, see the [keno odds chart for 1 to 10 spots](https://labelgeneraltypify.github.io/provably-fair-guide/keno-odds/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify).

## Tests

```bash
python3 -m unittest -v          # 14 tests, Python package and CLI
node --test tests/keno.test.mjs # 5 tests, browser module (Node 18+)
```

The Python tests compare known fractions (4 of 4 is 969/316,316, 5 of 5 is 51/79,079, 10 of 10 is 17/151,499,090), check that each distribution sums to 1 and that the average catch equals `s/4`, rerun 200,000 seeded random draws for a 4-spot against the formula, and confirm the returns of the sample files. The Node tests check that `keno.js` reproduces the same fractions and returns, so the web page and the CLI cannot drift apart.

`tools/banner.py` draws the banner and needs Pillow. Nothing else in the repository does.

## FAQ

**How are keno odds calculated?**
Count the draws that catch exactly your number of spots, `C(s, h) × C(80 − s, 20 − h)`, and divide by all possible draws, C(80, 20). The calculator does this with whole numbers, so the result is exact.

**What is the best number of spots to play in keno?**
The odds alone cannot answer that, because return depends on the paytable, and games pay each spot count differently. Run `keno-odds return` on the paytable of every spot count you are considering and compare the expected return lines. The highest one loses the least on average, and any return under 100% loses money over many games.

**Does it matter which numbers I pick?**
No. Every set of 20 drawn numbers is equally likely, so any six numbers have the same 1 in 7,752.84 chance of being caught in full. The page [keno smart pick vs chosen numbers](https://labelgeneraltypify.github.io/provably-fair-guide/keno-smart-pick/?utm_source=github&utm_medium=readme&utm_campaign=LabelGeneralTypify) tests random, fixed and "hot" picks by simulation.

**What does the house edge mean for my bankroll?**
It is the average loss per unit staked over many games. With the sample 4-spot at 26.4786%, a long series of 1-unit bets loses about 26 units per 100 played. A short session can end up or down by far more than that.

**Can I use it for a game that draws a different number of balls?**
Yes, if numbers are drawn without replacement from one pool. Pass `--pool` and `--drawn` on the command line, add `pool:` and `drawn:` to the paytable file, or change the two fields on the web page. Games with bonus multipliers or extra balls need their own math.

## License

MIT, see [LICENSE](LICENSE).
