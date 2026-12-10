k,p=map(int,input().split())

nums = [ [] for i in range(10)]

current = []

def form(n, currentindex=0):
    if(currentindex == n):
        res = ''.join(current)
        res += res[::-1]
        res = int(res)
        nums[n].append(res)
        return
    startnum = 0
    if(currentindex == 0):startnum = 1
    for i in range(startnum, 10):
        current.append(str(i))
        form(n, currentindex + 1)
        current.pop()

for i in range(1, 6):
    form(i)

alll = []

for i in range(1, 6):
    alll.extend(nums[i])

res = sum(alll[:k]) % p

print(res)