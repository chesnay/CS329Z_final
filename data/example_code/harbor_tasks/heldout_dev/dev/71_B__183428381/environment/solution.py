n, k, t = map(int,input().split())
t = t/100*n
print(" ".join(map(str,
    [k]*int(t) + [int((t-int(t))*k)] + [0]*(n-int(t)-1))))