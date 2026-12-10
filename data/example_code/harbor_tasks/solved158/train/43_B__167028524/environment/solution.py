line1 = input()
line2 = input()
cont, ans = {}, 'YES'
for i in range(len(line1)):
    if line1[i] in cont:
        cont[line1[i]] += 1
    else:
        cont[line1[i]] = 1

del cont[' ']

for i in range(len(line2)):
    if line2[i] in cont:
       cont[line2[i]] -= 1
       if cont[line2[i]] < 0:
          ans = "NO"
          break
    elif line2[i] != ' ':
        ans = "NO"

print(ans)