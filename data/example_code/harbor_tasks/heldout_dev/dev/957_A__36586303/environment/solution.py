n=int(input())
s=input()
j=s.count("?")
c=0
for i in range(0,len(s)-1):
    if(s[i]==s[i+1] and s[i]!='?'):
        print("No")
        exit()
    if(s[i]=='?'):
        if(s[i-1]!=s[i+1] and s[i-1]!='?' and s[i+1]!='?'):
            c+=1
if(c==j):
    print("No")
    exit()
print("Yes")