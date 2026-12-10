"""Exact keno probabilities and paytable return.

A keno draw picks `drawn` numbers from a pool of `pool` without replacement.
A ticket with `spots` marked numbers catches `h` of them with probability

    C(spots, h) * C(pool - spots, drawn - h) / C(pool, drawn)

which is the hypergeometric distribution. Everything here is exact
(fractions.Fraction); floats appear only when results are printed.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from math import comb, sqrt
from typing import Dict, Mapping

POOL = 80
DRAWN = 20


def _check(spots: int, pool: int, drawn: int) -> None:
    if not (0 < drawn <= pool):
        raise ValueError(f"drawn must be between 1 and pool ({pool}), got {drawn}")
    if not (0 < spots <= pool):
        raise ValueError(f"spots must be between 1 and pool ({pool}), got {spots}")


def hit_probability(spots: int, hits: int, pool: int = POOL, drawn: int = DRAWN) -> Fraction:
    """Exact probability that a `spots`-spot ticket catches exactly `hits` numbers."""
    _check(spots, pool, drawn)
    if hits < 0 or hits > spots or hits > drawn or spots - hits > pool - drawn:
        return Fraction(0)
    return Fraction(comb(spots, hits) * comb(pool - spots, drawn - hits), comb(pool, drawn))


def distribution(spots: int, pool: int = POOL, drawn: int = DRAWN) -> Dict[int, Fraction]:
    """Probability of every catch from 0 to `spots`. The values sum to exactly 1."""
    return {h: hit_probability(spots, h, pool, drawn) for h in range(spots + 1)}


@dataclass(frozen=True)
class PaytableResult:
    spots: int
    expected_return: Fraction      # paid back per 1 staked, stake included in the payout
    hit_frequency: Fraction        # probability that the ticket pays anything
    std_dev: float                 # standard deviation of the payout per 1 staked

    @property
    def house_edge(self) -> Fraction:
        return 1 - self.expected_return


def paytable_return(spots: int, pays: Mapping[int, float], pool: int = POOL,
                    drawn: int = DRAWN) -> PaytableResult:
    """Expected return of a paytable.

    `pays` maps catches to the total amount returned for a 1-unit bet
    (a 1-spot that "pays 3" returns 3 units, the stake included).
    Catches missing from the table pay 0.
    """
    for h in pays:
        if not 0 <= h <= spots:
            raise ValueError(f"paytable lists {h} catches on a {spots}-spot ticket")
    dist = distribution(spots, pool, drawn)
    exact = {h: Fraction(str(v)) for h, v in pays.items()}
    mean = sum(dist[h] * exact.get(h, 0) for h in dist)
    second = sum(dist[h] * exact.get(h, 0) ** 2 for h in dist)
    hit = sum(dist[h] for h, v in exact.items() if v > 0)
    return PaytableResult(spots, mean, Fraction(hit), sqrt(float(second - mean * mean)))
