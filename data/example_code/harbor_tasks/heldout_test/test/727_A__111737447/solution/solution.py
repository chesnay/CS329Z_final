a,b=map(int, input().split())
x=[b]
while a<b:
  if b%2==1 and b%10!=1: break
  if b%10==1: b=b//10
  else: b=b//2
  x.append(b)
if a!=b: print("NO")
else: 
  print("YES")
  print(len(x))
  print(*x[::-1])