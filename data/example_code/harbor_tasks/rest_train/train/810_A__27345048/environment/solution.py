n,k = map(int, input().split(" "))
l = sum(int(x) for x in input().split())
a = round(l/n)
added=0
while a!=k :
    l+=k
    added+=1
    n+=1
    if l/n + 0.5 == k: break
    a=round(l/n)

print(added)