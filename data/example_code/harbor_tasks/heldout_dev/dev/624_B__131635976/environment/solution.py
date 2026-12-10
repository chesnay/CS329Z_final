input()
a = list(map(int, input().split()))
a.sort(reverse=True)
sum = a[0]
for i in range(1,len(a)):
    if min(a[i],a[i-1]-1) > 0:
        sum += min(a[i], a[i-1]-1)
        a[i] = min(a[i], a[i-1]-1)
        #print(sum)
print(sum)