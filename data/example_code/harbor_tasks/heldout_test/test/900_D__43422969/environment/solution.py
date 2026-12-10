import math

mod=int(10e9+7)
a,b=input().split(" ")
a = int(a)
b = int(b)
if b%a:
	print(0)
else:
    b=int(b/a)
    arr=[]
    for x in range(0,int(math.sqrt(b))):
        if b%(x+1)==0:
            arr.append(x+1)
            arr.append(int(b/(x+1)))
    arr=sorted(arr)
    cop2=arr[::]    
    for i in range(len(arr)):
        cop2[i]=pow(2,arr[i]-1,mod)
        for j in range(i):
            if arr[i]%arr[j]==0:
                cop2[i]-=cop2[j]
    print(cop2[-1]%mod)