s=input()
while s==s[::-1] and s!='':
    s=s[1:]
print(len(s))