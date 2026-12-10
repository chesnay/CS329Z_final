a,b,s=map(int,input().split())
s-=abs(a)+abs(b)
print(['No','Yes'][s>=0 and s%2==0])