x = int(input())
answer = [x]
for i in range(1, len(str(x))):
    answer.append(x - x % (10**i) - 1)
answer.sort(key=lambda j: sum([int(i) for i in str(j)]), reverse=True)
print(answer[0])