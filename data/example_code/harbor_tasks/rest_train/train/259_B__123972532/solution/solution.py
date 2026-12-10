l,q=[0]*3,0
for i in range(3):l[i]=list(map(int,input().split()));q+=sum(l[i])
for i in range(3):l[i][i]=q//2-sum(l[i]);print(*l[i])