def check(n,m):
    a=b=0 
    for i in range(len(n)):
        if n[i]>m:
            a=i 
            break
    n=n[::-1]
    for j in range(len(n)):
        if n[j]>m:
            b=(len(n)-1)-j
            break
    return a,b
             
            

a,b=map(int,input().split())
n=[*map(int,input().split())]
x=check(n,b)
if x==(0,0):
    print(len(n))
else:
    print(len(n)-len([*range(x[0],x[1]+1)]))