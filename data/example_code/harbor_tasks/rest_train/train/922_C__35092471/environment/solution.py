n, k = [int(i) for i in input().split()]

def gcd(a, b):
 while(b != 0):
  a, b = b, a%b
 return a

def lcm(a, b):
 return a*b/gcd(a, b)


ans = 1
if(k > 50):
 print("no")
else:
 for i in range(2, k):
  ans = lcm(ans, i)

 if((n+1) % k == 0):
  print("yes")
 else:
  print("no")