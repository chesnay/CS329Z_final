def prime(m):
  i=2
  while i*i<=m:
    if m%i==0:
      return 0
    i+=1
  return 1
n=int(input())
if prime(n):print(1)
elif n%2==0 or prime(n-2):print(2)
else:print(3)