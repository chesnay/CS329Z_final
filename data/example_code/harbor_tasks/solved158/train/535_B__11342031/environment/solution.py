x = int(input())
def from10to2(x):
    if x == 0:
        return 0
    else:
        n = ""     
        while x > 0:
            y = str((x % 3)%2)
            n = y + n
            x = int((x / 3))
        a = list(map(str, n))
        s = ""
        for i in range(0, len(n)):
            if a[i] == "0":
                s += "4"
            else:
                s += "7"
        return(s)
def from2to10(x):
    return (int(n, 2))
a = []
for i in range((len(str(x))+1)**4):
    if a.count(int(from10to2(i))) == 0:
        a.append(int(from10to2(i)))
a = sorted(list(set(a)))
print(a.index(x))