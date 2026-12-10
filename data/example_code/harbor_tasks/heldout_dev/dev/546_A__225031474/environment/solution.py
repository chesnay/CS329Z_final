k,n,w=map(int,input().split())
cost=k
save=n
for i in range(0,w+1):
    cost= cost+k*i

output=abs(cost-save-k)
if cost<=save:
    print(0)
else:
    print(output)