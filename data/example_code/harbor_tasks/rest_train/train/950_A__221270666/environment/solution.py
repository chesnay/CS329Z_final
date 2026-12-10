####  A. Left-handers, Right-handers and Ambidexters

l, r, a = map(int, input().split())

while (a > 0) and (l or r >0):
    if l > r:
        r += 1
    else:
        l += 1
    a -= 1

# print(l , r, a)

team_size = min(l, r) * 2 + a

print(team_size)