n=int(input())
a=list(map(int,input().split()))
print(max([min([a[i+2]-a[i] for i in range(n-2)])]+[a[i+1]-a[i] for i in range(n-1)]))