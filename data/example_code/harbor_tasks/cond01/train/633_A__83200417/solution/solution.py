a,b,c=map(int , input().split())
i=0
s='No'
while i<=c: s=s if(c-i)%b else 'YES';i+=a
print(s)