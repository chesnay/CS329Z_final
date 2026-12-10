'''
https://codeforces.com/problemset/problem/344/B
'''

x1, x2, x3 = map(int, input().split())

c = (x1 + x3 - x2) // 2

if (x1 + x3 - x2) % 2 != 0 or x1 - c < 0 or x3 - c < 0:
    print("Impossible")
else:
    print(x1 - c, x3 - c, c)