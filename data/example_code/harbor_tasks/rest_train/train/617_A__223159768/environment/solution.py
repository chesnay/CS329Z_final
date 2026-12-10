x=int(input())
if x<=5:
  print(1)
else:
  a=x%5
  aa=x//5
  b=a%4
  bb=a//4
  c=b%3
  cc=b//3
  d=c%2
  cc=c//2
  print(aa+bb+cc+d)