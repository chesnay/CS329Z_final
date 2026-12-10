def isprime(n) : 
 
    # Corner cases 
    if (n <= 1) : 
        return False
    if (n <= 3) : 
        return True
 
    # This is checked so that we can skip 
    # middle five numbers in below loop 
    if (n % 2 == 0 or n % 3 == 0) : 
        return False
 
    i = 5
    while(i * i <= n) : 
        if (n % i == 0 or n % (i + 2) == 0) : 
            return False
        i = i + 6
 
    return True
 

n = int(input())
s = input()

arr = [int(i) for i in s]
ans = []

tmp = []
for i in range(n):
    
    if arr[i]==1:
        continue
    
    elif not isprime(arr[i]):
        
        if arr[i]==6:
            ans.append(5)
            tmp.extend([3,2])
        elif arr[i]==4:
            ans.append(3)
            tmp.extend([2,2])
        elif arr[i]==9:
            ans.append(7)
            tmp.extend([3,3,2,2,2])
        elif arr[i]==8:
            ans.append(7)
            tmp.extend([2,2,2])
            
    else:
        ans.append(arr[i])
        
tmp.sort(reverse = True)

while(tmp and tmp[0]==3):
    ans.append(tmp.pop(0))
    tmp.pop(-1)
    
ans.sort(reverse = True)
if tmp:
    ans.extend(tmp)
    
tt = [str(i) for i in ans]
x = ''.join(tt)

print(max(int(s),int(x)))