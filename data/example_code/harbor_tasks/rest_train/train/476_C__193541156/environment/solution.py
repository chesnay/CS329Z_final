x,y = map(int,input().split())
mod = 1000000007
X = (x*(x+1)/2)%mod
Y = (y*(y-1)/2)%mod
X1 = (X*y+x)%mod
print(int((X1*Y)%mod))