def C():
    c, hr, hb, wr, wb = map(int, input().split())
    s = 0
    if hr * wb > hb * wr:
        k = c // wr
        for nr in range(k, max(-1, k - 10000), -1):
            s = max(s, nr * hr + hb * ((c - wr * nr) // wb))
    else:
        k = c // wb
        for nb in range(k, max(-1, k - 10000), -1):
            s = max(s, nb * hb + hr * ((c - wb * nb) // wr))
    return s
print(C())