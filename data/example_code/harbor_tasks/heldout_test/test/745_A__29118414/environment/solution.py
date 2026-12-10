import math
from collections import Counter
from functools import reduce

s = input()
c = Counter(s)

s1 = [v for k, v in c.most_common()]
c1 = Counter(s1).most_common()

x = [k for k, v in c1]
gcd = reduce(math.gcd, x)

n = 0
for k, v in c1:
    n += (k//gcd)*v
print(n)