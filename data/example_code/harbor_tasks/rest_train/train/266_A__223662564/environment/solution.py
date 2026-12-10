n = int(input())
s = input()
count = 0
i = 1
while i < (n-1):
    try:
        if s[i] == s[i-1] or s[i] == s[i+1]:
            s = s[:i] + s[i+1:]
            count += 1
        else:
            i += 1
    except:
        break
print(count)