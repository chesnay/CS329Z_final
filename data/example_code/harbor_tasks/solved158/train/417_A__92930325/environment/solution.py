I=lambda:map(int,input().split());c,d=I();n,m=I();k=int(input());l=n*m-k;z=min(l//n*c,l*d)+min(c,l%n*d)
print(z if z>0 else 0)