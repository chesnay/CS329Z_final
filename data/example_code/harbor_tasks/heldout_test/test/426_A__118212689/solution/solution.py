i=lambda:map(int,input().split())
_,b=i();a=[*i()]
print('YNEOS'[b<sum(a)-max(a)::2])