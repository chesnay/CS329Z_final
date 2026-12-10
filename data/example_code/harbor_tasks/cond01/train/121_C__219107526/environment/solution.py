def lucky(x):
    s = str(x)
    return s.count('4') + s.count('7') == len(s)

def Gen_lucky(n):
    s = str(n)
    if s < '4':
        return 0
    if s < '7':
        return 1
    return 2 ** len(s) - 2 ** s.index('4') - 2 ** s.index('7')

def Form(X, k):
    if k == 0:
        return X
    idx, r = divmod(k, F[len(X) - 1])
    h = X.pop(idx)
    return [h] + Form(X, r)

F = [1]
p = 1
for i in range(1, 20):  # Adjust the range accordingly
    p *= i
    F.append(p)

n, k = map(int, input().split())

if n <= 14:
    if k > F[n]:
        print(-1)
    else:
        L = Form(list(range(1, n + 1)), k - 1)
        x = sum(1 for i in range(n) if lucky(i + 1) and lucky(L[i]))
        print(x)
else:
    L = Form(list(range(n - 14, n + 1)), k - 1)
    x = sum(1 for i in range(n - 14, n + 1) if lucky(L[i - n + 14]) and lucky(i))
    print(x)