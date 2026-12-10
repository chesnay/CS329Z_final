n, m = list(map(int, (input().split())))
pairs = 0

if (n + m <= 5):
    print(0)
else:
    for i in range(1, n + 1):
        a = 5 * (1 + i // 5) - i
        n_t = ((m - a) // 5 + 1)
        pairs += n_t
    print(pairs)