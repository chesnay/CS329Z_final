import math
s=list(map(int,input().split( )))
s[2],s[3]=s[2]//math.gcd(s[2],s[3]),s[3]//math.gcd(s[2],s[3])
if s[0]<s[2] or s[1]<s[3]:
    print(0,0)
else:
    u=int(s[0]/s[2])*s[3]
    u=min(u,int(s[1]/s[3])*s[2])
    print(u//s[3]*s[2],u)