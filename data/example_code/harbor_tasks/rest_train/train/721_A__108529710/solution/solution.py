input()
a = [len(i) for i in input().split('W') if i]
print(len(a), *a)