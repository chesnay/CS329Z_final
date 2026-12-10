l=[]
for i in range(5):
  n=input().split()
  l.append(n)
if int(l[0][0])==1 or int(l[0][4])==1 or int(l[4][4])==1 or int(l[4][4])==1:
  print(4)
if int(l[0][1])==1 or int(l[0][3])==1 or int(l[4][1])==1 or int(l[4][3])==1 or int(l[1][0])==1 or int(l[1][4])==1 or int(l[3][0])==1 or int(l[3][4])==1:
  print(3)
if int(l[0][2])==1 or int(l[2][0])==1 or int(l[2][4])==1 or int(l[4][2])==1 or int(l[1][1])==1 or int(l[1][3])==1 or int(l[3][1])==1 or int(l[3][3])==1:
  print(2)
if int(l[1][2])==1 or int(l[2][1])==1 or int(l[2][3])==1 or int(l[3][2])==1:
  print(1)
if int(l[2][2]):
  print(0)