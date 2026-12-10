a,b,c,d=map(int,input().split())
a=max(3*a//10,a-a//250*c)
b=max(3*b//10,b-b//250*d)
print([['Tie','Misha'][a>b],'Vasya'][a<b])