lets = input()

ans = []
vowels = 'aeiouyAEIOU'
for i in lets:
    if i in vowels:
        continue
    else:
        ans.append('.')
        ans.append(i.lower())
print(''.join(ans))