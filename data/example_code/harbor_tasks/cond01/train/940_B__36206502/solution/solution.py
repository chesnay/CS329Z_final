n=int(input())
k=int(input())
A=int(input())
B=int(input())

c=0
if(k>1):
    while(((n//k)*A*(k-1))>B):
        c+=(n%k)*A+B
        n//=k

c+=(n-1)*A
print(c)