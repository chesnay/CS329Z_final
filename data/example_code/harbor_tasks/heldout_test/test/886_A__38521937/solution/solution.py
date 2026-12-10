from itertools import permutations
print(['NO','YES'][any(sum(x[:3]) == sum(x[3:]) for x in permutations(map(int, input().split())))])