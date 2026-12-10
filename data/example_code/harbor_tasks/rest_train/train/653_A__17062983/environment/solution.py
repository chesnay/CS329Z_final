import sys

n = int(input())
a = input().split()
a = list(set(a))
a.sort()
i = 2
while i < len(a):
    if int(a[i - 2]) == int(a[i]) - 2:
        print("YES\n")
        sys.exit()
    i += 1
print("NO\n")