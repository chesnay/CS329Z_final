k = int(input().split()[1])
s = input().strip(".#")
print("YES" if (len(s)-1)%k == 0 and '#' not in s[::k] else "NO")