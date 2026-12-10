def max_2(arr, ind):
    maxim = [[-1, -1], [-1, -1]]
    for i in range(len(arr)):
        if arr[i] > maxim[0][0] and i != ind:
            maxim[1][0] = maxim[0][0]
            maxim[1][1] = maxim[0][1]
            maxim[0][0] = arr[i]
            maxim[0][1] = i
    return maxim


def next_max(arr, rasp):
    maxim = -1
    ind = -1
    for i in range(len(arr)):
        if rasp[i] == True:
            continue
        if maxim < arr[i]:
            maxim = arr[i]
            ind = i
    return (maxim, ind)


students = []
for i in range(5):
    students.append(list(map(int, input().split())))

happiness = [[0] * 5 for i in range(5)]
for i in range(5):
    for j in range(i, 5):
        happiness[i][j] = students[i][j] + students[j][i]
        happiness[j][i] = happiness[i][j]

queue = [0] * 5
rasp = [False] * 5
max_sum = [0, 0]

for i in range(5):
    maxim = max_2(happiness[i], i)
    if maxim[0][0] + maxim[1][0] > max_sum[0]:
        max_sum[0] = maxim[0][0] + maxim[1][0]
        max_sum[1] = i
queue[3] = max_sum[1]
place_4 = max_2(happiness[max_sum[1]], max_sum[1])
max_n = []
rasp[queue[3]] = True
rasp[place_4[0][1]] = True
rasp[place_4[1][1]] = True
max_n.append(next_max(happiness[place_4[0][1]], rasp))
max_n.append(next_max(happiness[place_4[1][1]], rasp))

if max_n[0][0] > max_n[1][0]:
    queue[2] = place_4[0][1]
    queue[4] = place_4[1][1]
    queue[1] = max_n[0][1]
else:
    queue[2] = place_4[1][1]
    queue[4] = place_4[0][1]
    queue[1] = max_n[1][1]
rasp[queue[1]] = True
j = 0
while rasp[j] != False:
    j += 1
queue[0] = j

result = happiness[queue[0]][queue[1]] + 2 * happiness[queue[2]][queue[3]
                                                                 ] + happiness[queue[1]][queue[2]] + 2 * happiness[queue[3]][queue[4]]
print(result)