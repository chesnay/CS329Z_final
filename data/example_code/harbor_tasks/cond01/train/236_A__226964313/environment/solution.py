# your code goes
x=[]
a=str(input())
dist_num=0
for i in range(len(a)):
     x.append(a[i])
for i in range(len(x)):
     b=x.count(x[i])
     if b<=1:
          dist_num+=1
     if b>1:
          x.append(a[i])
          dist_num+=b 
          if a[i] in x:
               dist_num-=1
if dist_num %2 ==0:
     print("CHAT WITH HER!")
else:
     print("IGNORE HIM!")