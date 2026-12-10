n=int(input())
s=list(map(int,input().split()))
i=-1
while n>0:
    i=(i+1)%7
    n-=s[i]
print(i+1)