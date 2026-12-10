j,k=map(int,input().split())
while j*(j+1)//2*5>240-k:j-=1
print(j)