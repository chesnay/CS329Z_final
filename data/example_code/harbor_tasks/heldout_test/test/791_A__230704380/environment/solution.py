n=input("")
l=int(n[0])
b=int(n[2:])
y=0
if b!=l:
    while l<=b : 
      l=l*3 
      b=b*2 
      y=y+1
else : 
    y=1
print(y)