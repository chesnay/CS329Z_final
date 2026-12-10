# inp = lambda :list(map(int, input().split()))

c = list(map(int, input().split()))

def tower(r1, c1, r2, c2):
    if r1 - r2 == 0 or c1 - c2 == 0:
        return 1
    return 2

def eleph(r1, c1, r2, c2):
    if abs(r1-c1)%2 != abs(r2-c2)%2 or (r1 == r2 and c1 == c2):
        return 0
    if not (r1 == r2 or c1 == c2) and (abs(r1-c1) == abs(r2-c2) or r1+c1 == r2 + c2):
        return 1
    return 2

def king(r1, c1, r2, c2):
    return max(abs(r1-r2), abs(c1-c2))

print(' '.join(str(i) for i in (tower(*c), eleph(*c), king(*c))))

# 1 2 3 2
#
# 1 1 2
#
# 1 2 2