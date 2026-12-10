s=[int(x) for x in input().split()]
ari=set([s[i+1]-s[i] for i in range(3)])
geo=set([s[i+1]/s[i] for i in range(3)])
if len(ari)==1:
    print( s[3]+ari.pop() )
elif len(geo)==1:
    print( int(s[3]*geo.pop()) )
else:
    print(42)