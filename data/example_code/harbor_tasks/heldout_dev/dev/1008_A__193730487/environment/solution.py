s = input().strip()
vowels = set(['a', 'e', 'i', 'o', 'u'])
i = 0
while i < len(s):
    if s[i] == 'n':
        i += 1
    elif s[i] not in vowels and (i == len(s) - 1 or s[i + 1] not in vowels):
        print("NO")
        break
    i += 1
else:
    print("YES")