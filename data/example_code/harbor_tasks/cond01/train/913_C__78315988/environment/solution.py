import sys

sys.setrecursionlimit(2000)

n, L = [int(x) for x in input().split()]
costs = [int(x) for x in input().split()]

def solve(L, costs):
    if L <= 0:
        return 0

    # Here, either we use the lowest cost per liter that still has something remaining,
    # or the lowest cost that is over the cost.
    lowest_cost_per_liter, cost, power = min(
        ((cost / 2 ** power, cost, power) for power, cost in enumerate(costs) if 2 ** power <= L)
    )

    lowest_cost_total = min(
        (cost for power, cost in enumerate(costs) if 2 ** power >= L),
        default=None
    )

    if lowest_cost_total is not None:
        return min(lowest_cost_total, cost + solve(L - 2 ** power, costs))
    else:
        return cost + solve(L - 2 ** power, costs)

# A quick optimization - we can assume we'll always use the lowest cost per liter
# when available.
lowest_cost_per_liter, cost, power = min((cost / 2 ** power, cost, power) for power, cost in enumerate(costs))
liters = 2 ** power

start_cost = cost * (L // liters)
L = L % liters

print(start_cost + solve(L, costs))