"""How much would the top prize of the sample 4-spot need to pay to break even?"""

from keno_odds import distribution, paytable_return

pays = {2: 1, 3: 5, 4: 100}
now = paytable_return(4, pays)
print(f"return now: {float(now.expected_return):.4%}")

d = distribution(4)
lower = d[2] * pays[2] + d[3] * pays[3]
top = (1 - lower) / d[4]
print(f"4 of 4 must pay {float(top):.2f} for 1 to reach 100%")
print(f"exact value: {top}")
assert paytable_return(4, {**pays, 4: top}).expected_return == 1
