from collections import Counter

k = int(input())
s = ""
for i in range(4):
    s+=input()

print(["YES", "NO"][Counter(s).most_common()[0][1] > 2*k and s.count(".")!=len(s)])