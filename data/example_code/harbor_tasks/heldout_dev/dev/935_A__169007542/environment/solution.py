n = int(input())
ans = 0
if n %2 == 0 :
    for i in range(1,n):
        if n%i==0 :
            ans+=1
else:
    ans = 1 
print(ans)