from random import randint
from functools import reduce


def can_place(cur, freq):
    counts = list.copy(freq)

    for i in cur:
        counts[int(i)] -= 1

    counts = sorted( reduce(lambda x,y: x+y, [[str(i)]*counts[i] for i in range(10) if counts[i] > 0], []) )

    return cur + ''.join(counts)

n = int(input())
b = int(input())

length = len(str(n))

freq = [0]*10
for i in str(n):
    freq[int(i)] += 1

ans = ''

for i in reversed(range(length)):
    for j in range(9, -1, -1):
        if freq[j] == 0:
            continue

        cur_ans = int(can_place(ans + str(j), freq))

        if cur_ans > b:
            continue
        else:
            ans += str(j)
            break

print(ans)