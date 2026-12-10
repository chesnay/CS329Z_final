r=lambda:map(int,input().split())
a,b=r();t,d=r()
print(sum(min(a+d*i,b+d*(t-i-1)) for i in range(t)))