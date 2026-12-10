a=list(map(int,input().split()));b=0
for i in a:b=[b,[max(b,2*i),max(b,3*i)][a.count(i)>2]][a.count(i)>=2]
print(sum(a)-b)