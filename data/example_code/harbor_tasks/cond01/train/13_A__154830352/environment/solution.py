a=int(input())

djel=[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]

zbr,br=0,0

for i in range(2,a):
    br+=1
    x=a
    ost=[]
    while x>0:
        ost.append(x%i)
        x=x//i
        
    zbr+=sum(ost)    

for i in djel:
    while zbr%i==0 and br%i==0:
        zbr//=i
        br//=i

rj=str(zbr)+'/'+str(br)
print(rj)