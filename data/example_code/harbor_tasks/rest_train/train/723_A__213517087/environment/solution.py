a,b,c = map(int, input().split())
x=min(abs(a-b),abs(a-c))
y=abs(b-c)
print(x+y)