a,b=map(int,input().split())
for i in range(10000):
  if b*i>a:
    print(b*i)
    break