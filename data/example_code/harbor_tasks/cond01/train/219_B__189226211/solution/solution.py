p,d=map(int,input().split())
p+=1
ans=p
i=10
while True:
    if p%i<=d:
        ans=p-p%i
    else:
        break
    i*=10
print(ans-1)