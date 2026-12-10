x = int(input())
l = 1
p = 1
sm = 0
while l < x:
    p += 1
    sm += p
    l += sm
print(p) if x == 1 else print(p - 1)