def zhishu(m):
 i=2
 while i*i<=m :
   if m%i==0 :
    return False
   else :
    i=i+1
 return True
n=int(input())
p=1
if n==2 or n%2!=0 :
 while n-2>0 :
  if zhishu(n)==True:
   break
  k=n-2
  while zhishu(k)==False:
   k=k-1
  n=n-k
  p=p+1
else :
 p=2
print(p)