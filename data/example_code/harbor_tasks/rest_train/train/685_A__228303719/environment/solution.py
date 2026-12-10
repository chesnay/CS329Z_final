from itertools import permutations


def convert(num):
    digits = "0123456789ABCDEF"
    res = ''

    if num == 0:
        return '0'

    if num == 7:
        return '10'

    while num > 0:
        if num < 7:
            res += digits[num]
        else:
            res += digits[num % 7]
        num //= 7
    return res


def solve():
    n, m = map(int,input().split())
    a = list(permutations([0, 1, 2, 3, 4, 5, 6]))

    mm = convert(m-1)
    nn = convert(n-1)

    if len(str(int(mm))) < len(mm):
        mm = int(mm[::-1])

    if len(str(int(nn))) < len(nn):
        nn = int(nn[::-1])

    nn = int(nn)
    mm = int(mm)

    max_n = len(str(nn))
    max_m = len(str(mm))

    if max_n + max_m > 7:
        print(0)
        return

    v = set()
    for perm in a:
        left, right = list(perm[:max_n]), list(perm[max_n+1:(max_m+1+max_n)])

        if len(right) == 0:
            hh = perm[-1]
            right.append(hh)

        num_left = ''
        num_right = ''

        for i in left:
            num_left += str(i)
        for j in right:
            num_right += str(j)

        if nn < int(num_left) or mm < int(num_right):
            continue

        r = list(left + right)

        v.add(tuple(r))

    print(len(v))


solve()