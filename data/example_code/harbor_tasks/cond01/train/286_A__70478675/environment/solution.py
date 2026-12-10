n=int(input())
if n==1:from sys import exit;print(1);exit()
res=[0]*n
res[0]=2
i=0
while i<n:
    x=res[i]-1
    if res[x]>0:
        if x==0:
            if res[x]==n-i:break
        from sys import exit
        print(-1);exit()
    res[x]=n-i
    i=x
if res[n//2]==0:res[n//2]=n//2+1
if 0 in res:print(-1)
else:print(*res)