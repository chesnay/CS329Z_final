l={}
def f(a,b,i,j):
 if min(a,b,i,j)<0:return 0
 if a==0 and b==0:return 1
 v=(a,b,i,j)
 if not v in l:l[v]=(f(a-1,b,i-1,y)+f(a,b-1,x,j-1))%10**8
 return l[v]
n,m,x,y=map(int,input().split())
print(f(n,m,x,y))