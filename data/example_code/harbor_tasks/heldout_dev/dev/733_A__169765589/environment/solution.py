s = input()
vowels = ['A', 'E', 'I', 'O', 'U', 'Y']

jumps = []
j = 0
k = 0

while j < len(s):
    if s[j] in vowels:
        if len(jumps) == 0:
            jumps.append(j)
        else:
            jumps.append(j - k)
        k = j
    j += 1

if len(jumps) == 1:
    jumps.append(len(s) - k)

if len(jumps) == 0:
    print(len(s) + 1)
else:
    print(max(jumps))