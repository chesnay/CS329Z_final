n = int(input())
W = list(map(int, input().split()))

print('NO' if sum(W)%200 or n%2 and W.count(100)<1 else 'YES')