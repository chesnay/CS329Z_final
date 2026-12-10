n = int(input())

holds = list(map(int, input().split()))

i = 0
min_differnce = {holds[1] - holds[0] : holds[1]}


while i < n - 2 :
    if (holds[i + 1] - holds[i]) < list(min_differnce.keys())[0]:
        min_differnce.clear()
        min_differnce[holds[i + 1] - holds[i]] = holds[i + 1]

    i = i + 1

holds.remove(list(min_differnce.values())[0])

max_difference = 0
i = 0
while i < n - 2 :
    if (holds[i + 1] - holds[i]) > max_difference:
        max_difference = holds[i + 1] - holds[i]
    i = i + 1

print(max_difference)