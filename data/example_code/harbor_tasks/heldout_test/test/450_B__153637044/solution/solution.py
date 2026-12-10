a,b=map(int,input().split())
l=[a-b,a,b,b-a,-a,-b]

print(l[int(input())%6]%(10**9+7))