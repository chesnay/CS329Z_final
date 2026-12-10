m,b=map(int,input().split())
ans=0
for i in range(b):
    x=m*(b-i);
    cnt=(x+1)*(i+1)*(x+i)
    cnt/=2
    ans=max(ans,cnt)
print(int(ans))