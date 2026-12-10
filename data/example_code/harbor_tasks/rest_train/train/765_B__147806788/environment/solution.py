n=input()
k=[]
p="abcdefghijklmnopqrstuvwxyz"
for i in range(len(n)-1):
    if n[i]<=n[i+1]:
        k+=n[i]
    else:
        if n[i+1] not in k:
            print("NO")
            exit()
s=set(n)
for i in range(len(s)):
    if p[i] not in s:
        print("NO")
        exit()
print("YES")