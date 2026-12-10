I=input
n=int(I())
a=list(map(int,I().split()))
s='DOWN'
if a[-1]==15:s='DOWN'
elif a[-1]==0:s='UP'
elif n==1:s=-1
elif a[-1]>a[-2]:s='UP'
print(s)