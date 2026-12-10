R=input
g=[list(R()) for _ in range(11)]
r,c=map(lambda x:(x-1)%3*4,map(int,R().split()))
f,d='.!'
for i in range(9):
    v,e=g[r+i//3],c+i%3
    if v[e]<'o':v[e]=f=d
for v in g:print(''.join(v).replace(f,d))