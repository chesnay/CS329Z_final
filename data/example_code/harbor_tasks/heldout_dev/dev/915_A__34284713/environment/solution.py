inp = input().split(" ")
k = int(inp[1])
k2 = 0
if k % 2 == 0:
    k2 = int(k / 2.0)
else:
    k2 = int(k / 3.0)
inp = input().split(" ")
cb = 0
for bs in inp:
    b = int(bs)
    if b > cb and k % b == 0:
        cb = b
    if cb >= k2:
        break
if cb > 0:
    print('{:d}'.format(int(k/cb)))