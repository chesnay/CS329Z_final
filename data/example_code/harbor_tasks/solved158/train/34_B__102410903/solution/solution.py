m = int(input().split()[1])
print(-sum(sorted(int(i) for i in input().split() if i < '0')[:m]))