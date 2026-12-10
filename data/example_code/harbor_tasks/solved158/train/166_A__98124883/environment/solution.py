x = input().split()
pro = []
time = []
counted = []

for i in range(int(x[0])):
    y = input().split()
    pro.append(int(y[0]))
    time.append(int(y[1]))
prosorted = sorted(pro,reverse=True)
need = prosorted[int(x[1])-1]
neededtime=[]
for i in range(len(pro)):
    if pro[i]==need:
        neededtime.append(time[i])

print(neededtime.count(min(neededtime)))