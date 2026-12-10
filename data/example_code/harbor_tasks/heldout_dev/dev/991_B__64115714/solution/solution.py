i=input;n=int(i());a=sorted(map(int,i().split()));k=0
while k*10+2*sum(a[k:])<9*n:k+=1
print(k)