a, b, c = map(int, input().split())


res = []
for i in range(1, 82):
    x = b * (i ** a) + c
    count = 0
    temp = x

    while temp > 0:
        count += temp % 10
        temp //= 10

    if count == i:
        res.append(x)

print(len(res))

for k in res:
    print(k, end = " ")
print()