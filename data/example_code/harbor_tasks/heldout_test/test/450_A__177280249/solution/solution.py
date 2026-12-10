n,m=map(int,input().split())
a=list((int(i)-1)//m for i in input().split())
print(n-a[::-1].index(max(a)))