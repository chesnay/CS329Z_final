def sub_lists (l1):
    l2 = []
    for i in range(len(l1) + 1):
        for j in range(i):
            l2.append(l1[j: i])
    return l2

n, vol = input().split()
n, vol = int(n), int(vol)
flag = 0

l = list(map(int, input().split()))
sub = sub_lists(l)
for i in sub:
    if len(i) == n - 1:
        if (sum(i) <= vol):
            flag = 1
            #print(i)
            
if flag == 1:
    print("YES")
else:
    print("NO")