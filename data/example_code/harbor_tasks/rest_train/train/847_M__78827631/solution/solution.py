input()
*a, = map(int, input().split())
b, c = a[-2:]
print((2 * c - b, c)[any(i - j != b - c for i, j in zip(a, a[1:]))])