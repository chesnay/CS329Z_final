n=int(input())
if n%400 ==0 or (n%4==0 and n%100!=0):
    i=2 
    n+=1
    x=1
else:
    x=0
    i=1 
    n+=1
while (i%7)!=0 :
    if n%400==0 or (n%4==0 and n%100!=0):
        i+=2
        n+=1
    else:
        i+=1
        n+=1
    if i%7==0 and x==1:
        if n%400==0 or (n%4==0 and n%100!=0):
            print(n)
            exit(0)
        else:
            i+=1
            n+=1
            
print(n)