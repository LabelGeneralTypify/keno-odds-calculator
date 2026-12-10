"""Command line: `keno-odds odds 6` and `keno-odds return paytables/4-spot.yaml`."""

from __future__ import annotations

import argparse
from typing import List, Optional

from .core import DRAWN, POOL, distribution, paytable_return
from .paytable import load


def _one_in(p) -> str:
    return f"{1 / float(p):,.2f}" if p else "never"


def _odds(args: argparse.Namespace) -> None:
    dist = distribution(args.spots, args.pool, args.drawn)
    print(f"{args.spots}-spot ticket, {args.drawn} of {args.pool} drawn")
    print(f"{'catch':>5}  {'probability':>13}  {'1 in':>16}  exact")
    for h, p in dist.items():
        print(f"{h:>5}  {float(p):>13.8%}  {_one_in(p):>16}  {p.numerator}/{p.denominator}")


def _return(args: argparse.Namespace) -> None:
    for path in args.paytables:
        table = load(path)
        res = paytable_return(table.spots, table.pays, table.pool, table.drawn)
        dist = distribution(table.spots, table.pool, table.drawn)
        print(f"{table.name or path}  ({table.spots}-spot, {table.drawn} of {table.pool})")
        print(f"{'catch':>5}  {'pays':>8}  {'probability':>13}  {'adds to return':>14}")
        for h in sorted(table.pays):
            p = dist[h]
            pay = table.pays[h]
            print(f"{h:>5}  {pay:>8g}  {float(p):>13.8%}  {float(p) * pay:>14.6f}")
        print(f"expected return  {float(res.expected_return):.4%}")
        print(f"house edge       {float(res.house_edge):.4%}")
        print(f"hit frequency    {float(res.hit_frequency):.4%}  (1 in {_one_in(res.hit_frequency)})")
        print(f"std dev per bet  {res.std_dev:.4f}")
        print()


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="keno-odds",
                                     description="Exact keno odds and paytable return.")
    sub = parser.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("odds", help="probability of every catch for one spot count")
    o.add_argument("spots", type=int)
    o.add_argument("--pool", type=int, default=POOL, help="numbers on the board (default 80)")
    o.add_argument("--drawn", type=int, default=DRAWN, help="numbers drawn (default 20)")
    o.set_defaults(func=_odds)
    r = sub.add_parser("return", help="expected return of one or more paytable files")
    r.add_argument("paytables", nargs="+")
    r.set_defaults(func=_return)
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"keno-odds: {exc}\n")
    return 0
