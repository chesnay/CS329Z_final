a, m = input().split()
a = int(a)
m = int(m)
while (a %m != 0 and a<100000):
  a = a+a%m
if a %m == 0:
  print('Yes')
else:
  print('No')