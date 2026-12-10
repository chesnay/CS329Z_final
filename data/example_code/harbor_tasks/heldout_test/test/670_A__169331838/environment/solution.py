n=int(input())
r=n%7
q=int(n/7)
if r>=2:
    k=2
else:
    k=r
maxi=(2*q)+k
if q==0 and r==6:
    mini=1
else:        
    mini=2*q
print(mini,maxi)