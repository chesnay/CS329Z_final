s=input()
L=list(s)
L.sort()
for i in range(len(L)):
    if L[i].islower():
        break
if  i <= len(s)//2:
    print(s.lower())
else:
    print(s.upper())