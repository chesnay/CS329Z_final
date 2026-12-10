d=lambda y: (y*365+y//4-y//100+y//400)%7
y=int(input())
t,tt=d(y-1),d(y)-d(y-1)
while True: 
   y+=1
   if d(y-1)==t and d(y)-d(y-1)==tt: print(y);break