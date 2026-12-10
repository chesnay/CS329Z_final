a = input().split()
k = [a.count(c) for c in a]
print((('Elephant','Bear')[1 in k],'Alien')[max(k) < 4])