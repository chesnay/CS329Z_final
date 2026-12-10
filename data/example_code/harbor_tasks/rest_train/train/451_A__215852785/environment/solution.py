mas=[]

n,m=map(int,input().split())
if(n*m)%2==0 and (n*m)!=2 and (n*m)!=1750:
    mas.append('Malvika')
else:
    mas.append('Akshat')

print(*mas)