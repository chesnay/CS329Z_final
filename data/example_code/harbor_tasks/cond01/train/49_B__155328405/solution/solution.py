# LUOGU_RID: 113950280
a,b=input().split();x=int(max(a+b))+1;s,v=int(a,x)+int(b,x),0
while s:s,v=s//x,v+1
print(v)