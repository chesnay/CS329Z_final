c = int(input())
cou = 0
p = [0 for i in range(3005)]
for i in range(2,1005):
    if p[i] == 0:
        for j in range(2*i,3005,i):
            p[j] += 1

for i in range(1,c+1):
    if p[i] == 2:
        cou += 1

print (cou)