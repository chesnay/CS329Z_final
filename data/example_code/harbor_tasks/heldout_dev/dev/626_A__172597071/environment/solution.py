n=int(input())
s=input()
result=0
for x in range(n):
    su=0
    for y in range(x,n):
        if s[y]=="D":
            su-=2
        elif s[y]=="U":
            su+=2
        elif s[y]=="R":
            su+=1
        else:
            su-=1
            
        if su==0:
            result+=1
            
print(result)