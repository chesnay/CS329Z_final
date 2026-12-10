f1, f2 = map(int, input().split())
n = int(input())
k = n%6
d = {0:f1-f2,
    1:f1,
    2:f2,
    3:f2-f1,
    4:-f1,
    5:-f2,
     }

f2 = d[k]

if f2>=0:
    print(f2)
else:
    print(1000000007+f2)