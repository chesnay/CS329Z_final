n,k=map(int,input().split())
w=p=0
for c in map(ord,sorted((input()))):
 if c-p>1:w+=c-96;p=c;k-=1
 if k==0:break
print((w,-1)[k>0])