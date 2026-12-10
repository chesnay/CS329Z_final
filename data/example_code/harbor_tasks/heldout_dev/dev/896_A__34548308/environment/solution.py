f = [0 for i in range(10)]
f[0] = 'What are you doing at the end of the world? Are you busy? Will you save us?'
for i in range(1, 10):
    f[i] = 'What are you doing while sending "' + f[i - 1] + '"? Are you busy? Will you send "' + f[i - 1] + '"?'
q = int(input())
for i in range(q):
    n, k = [int(i) - 1 for i in input().split()]
    n += 1
    if n <= 10:
        if (k <= len(f[n]) + 1):
            print(f[n][k], end='')
        else:
            print('.', end='')
    else:
        print('.', end='')