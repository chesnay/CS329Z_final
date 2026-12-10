# -*- coding: utf-8 -*-
n = int(input())
c1 = list(map(int, input().split(' ')))
c2 = list(map(int, input().split(' ')))
m1_add = []
m1_rem = []
m2_add = []
m2_rem = []
for i in range(1, 6):
    k1 = c1.count(i)
    k2 = c2.count(i)
    if k1>k2:
        m1_rem.append((k1-k2)//2)
        m2_rem.append(0)
        m1_add.append(0)
        m2_add.append((k1-k2)//2)
    else:
        m1_rem.append(0)
        m2_rem.append((k2-k1)//2)
        m1_add.append((k2-k1)//2)
        m2_add.append(0)
for i in range(5):
    for j in range(m1_add[i]):
        c1.append(i+1)
    for j in range(m2_add[i]):
        c2.append(i+1)
    for j in range(m1_rem[i]):
        c1.remove(i+1)
    for j in range(m2_rem[i]):
        c2.remove(i+1)
if sum([int(i) for i in c1]) == sum([int(i) for i in c2]):
    print(sum(m1_add))
else:
    print(-1)