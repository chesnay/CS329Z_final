#320A Magic Numbers
s=input()
x2=s.replace("144","2")
x1=x2.replace("14","2")
x=x1.replace("1","2")

if len(x)==x.count('2'):
  print("YES")
else:
  print("NO")