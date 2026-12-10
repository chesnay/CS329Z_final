n=int(input())
for i in range(n):a=abs(n//2-i);print(a*'*'+((n//2-a)*2+1)*'D'+a*'*')