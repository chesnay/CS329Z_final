n,c=map(int,input().split())
i=0
while c>i:c,i=c-i-1,(i+1)%n
print(c)