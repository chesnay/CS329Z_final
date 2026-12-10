x = int (input())
k=0
d=1
while d*2<x:
    while d*2<=x:
        d*=2
    k+=1
    x=x-d
    d=1
k+=x
print(k)