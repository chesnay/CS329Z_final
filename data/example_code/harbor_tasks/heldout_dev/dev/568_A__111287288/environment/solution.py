def f(s):
    for i in range(len(s)//2+1):
        if s[i]!=s[-1-i]:
            return False
    return True
z = 999999
arr = [1]*z
arr[0],arr[1] = 0,0
for i in range(2,1000):
    for j in range(i*i,z,i):
        arr[j] = 0
cntpal = cntprm = 0
i = 1
p,q = map(int,input().split())
k = p/q
m = k
while i<999999:
    if f(str(i)):
        cntpal += 1
    if arr[i]:
        cntprm += 1
    if cntprm/cntpal<=k:
        n = i
    i += 1
print(n)