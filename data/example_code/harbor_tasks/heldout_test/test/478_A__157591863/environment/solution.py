arr = tuple(map(int,input().split()))
x,sm = min(arr)-max(arr),sum(arr)
if x == 0:print(-1)
else:
    print(sm // len(arr) if sm % x == 0 else -1)