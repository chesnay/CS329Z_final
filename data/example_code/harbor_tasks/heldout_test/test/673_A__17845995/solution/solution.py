i=input
i()
l=0
for x in map(int,input().split()):
  if x>l+15:break
  l=x
print(min(90,l+15))