r1 = int(input().split()[1])
v1 = int("".join(input().split()), r1)

r2 = int(input().split()[1])
v2 = int("".join(input().split()), r2)

print('>' if v1 > v2 else ('<' if v1 < v2 else '='))