n = int(input())
X = [x for x in range(max(1, n - 99), n) if x + sum(map(int, str(x))) == n]

print(len(X))
print(*X)