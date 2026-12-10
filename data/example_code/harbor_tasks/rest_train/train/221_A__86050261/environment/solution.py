n=int(input())
l=list(range(1,n+1))

for i in range(n):
    l[i],l[i-1]=l[i-1],l[i]
print(*l[::-1])