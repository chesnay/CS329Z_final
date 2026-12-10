n=int(input())
a=[*map(int,input().split())]
b,c,*_=a
*_,d,e=a
print(e+(c-b)*(e-d==c-b))