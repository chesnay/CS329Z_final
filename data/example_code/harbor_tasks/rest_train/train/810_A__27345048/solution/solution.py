I=lambda:map(int,input().split())
n,k=I()
print(max(0,2*n*k-n-2*sum([*I()])))