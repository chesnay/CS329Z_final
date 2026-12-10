m = list(map(int,input().split()))
e = m[0]
n = m[1]
team = (e+n) // 3
if e == 0 or n == 0:
    print(0)
elif team <= e:
    print(team)
else:
    print(e)