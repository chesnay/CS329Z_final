y,k,n = map(int, input().strip().split(' '))
#lst = list(map(int, input().strip().split(' ')))
lst=[]
if k==n:
    print(n-y)
elif k>n:
    print('-1')
else:
    p=y//k
    s=(p+1)*k
    while(s<=n):
        lst.append(s-y)
        s+=k
        


    if len(lst)==0:
        print(-1)
    else:
        for j in range(len(lst)):
            print(lst[j],end=" ")