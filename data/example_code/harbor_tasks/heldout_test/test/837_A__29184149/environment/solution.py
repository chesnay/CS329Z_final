input()
s=input()
x,c=0,0
for i in range(len(s)):
    if ord(s[i])==32:
        if x<=c:
            x=c
            c=0
    elif s[i].isupper():
        c+=1
print(max(x,c))