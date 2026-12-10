a=[2,1,0,1,2]
for i in a:
 b=input()
 if"1"in b:print(i+a[b.find("1")//2])