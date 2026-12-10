A,g,b=map(int,input().split())
print(min(A+g,A+b,b+g,(A+b+g)//3))