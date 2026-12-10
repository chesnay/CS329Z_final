n = int(input())
a = list(map(int, input().split()))

count = 0
per = -1

for i in range(n):
    if a[i] == 1:
        if per == 1:
            count += 2
            per = 0
        elif per == 0:
            count += 1
        else:
            count +=1
            per = 0
    else:
        per += 1

print(count)