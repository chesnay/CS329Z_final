input()
Q = (''.join(input().split())).split('1')
res = 1
if len(Q) == 1:
    res = 0
Q = Q[1:-1]
for i in Q:
    res *= len(i) + 1
print(res)