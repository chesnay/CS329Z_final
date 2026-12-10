F,I,T=map(int,input().split())
a=[0]*I
for i in range(F):
 a=map(sum,zip(map(lambda x:int(x=='Y'),input()),a))
print(sum(int(x>=T)for x in a))#kitten