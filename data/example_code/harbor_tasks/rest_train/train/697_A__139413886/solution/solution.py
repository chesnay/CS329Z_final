t,s,x=map(int,input().split())
print('YNEOS'[x<t or (x-t)%s>1 or x==t+1::2])