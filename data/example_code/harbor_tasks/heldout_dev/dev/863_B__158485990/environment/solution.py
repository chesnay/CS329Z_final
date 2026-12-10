n = int(input())
k = n*2
weights = sorted(int(i) for i in input().split())
weights1 = weights.copy()
minimum = 9999999999
#print(weights)
for i in range(k):
    del weights[i]
    for j in range(k-1):
        del weights[j]
        l = []
        for u in range(0,k-2,2):
            l.append(weights[u+1]-weights[u])
        o = sum(l)
        if o < minimum:
            minimum = o
        weights = weights1.copy()
        #print(weights)
print(minimum)