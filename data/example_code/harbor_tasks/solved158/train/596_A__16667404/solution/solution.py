x=[]
y=[]
I=lambda:list(map(int,input().split()))
for _ in '0'*I()[0]:s=I();x+=[s[0]];y+=[s[1]]
t=(max(x)-min(x))*(max(y)-min(y))
print([t,-1][not t])