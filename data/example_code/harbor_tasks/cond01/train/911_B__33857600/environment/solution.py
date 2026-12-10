def main():
    N, A, B = map(int, input().split())

    if A + B == N:
        print(1)
        return

    plt_a = min(A, N)
    x = 0
    for i in range(1, plt_a):
        a = A // i
        b = B // (N - i)
        x = max(x, min(a, b))

    print(x)

main()