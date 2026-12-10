n=int(input())
lst=[]
lst1=[]
lst=input().split(" ")
a=0
b=0
c=0
d=0
for i in lst:
    lst1.append(int(i))
# print(lst1)

#for removing duplicate elements
lst2=list(set(lst1))

if 0 in lst2:
    lst2.remove(0)

if(len(lst2)>3):
    print(len(lst2))
else:   
    if 3 in lst2:
        a+=1
    if 2 and 3 in lst2:
        b+=1
    if 1 in lst2:
        c+=1
    for i in lst2:
        if i > 3:
            d+=1
    print(a+b+c+d)