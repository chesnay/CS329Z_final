n=int(input())
s=['o']*n
a=b=1
while b<=n:
 s[b-1]='O';a,b=b,a+b
print(''.join(s))