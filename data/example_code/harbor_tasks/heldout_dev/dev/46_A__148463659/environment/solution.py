n = int(input())
lis1 = []
lis2 = []
for k in range(1 , n+1):
    lis1.append(str(k))
i = 1
j = 1
c = n
c1 = 0
index = 0
while True:
    if i > c-1:
        if i >= c+n:
          c+=n
        lis2.append(lis1[i -c])
        j+=1
        i += j
    else:
        lis2.append(lis1[i])
        j += 1
        i+=j
    if n-1 == len(lis2):
        break
str = ""
for l in lis2:
    str+=l
str = " ".join(str)
print(str)