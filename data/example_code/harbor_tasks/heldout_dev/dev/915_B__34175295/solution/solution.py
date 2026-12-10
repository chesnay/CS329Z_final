n,p,l,r=map(int,input().split())
d,f=abs(p-l)+1,abs(p-r)+1
print(f*(r<n)if l==1 else d if r==n else min(d,f)+r-l+1)