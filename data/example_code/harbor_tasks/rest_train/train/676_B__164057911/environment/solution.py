def glassesFilled(n, t, level, idx, arr):
    if t <= 0 or level == n:
        return

    temp = arr[level][idx] + t
    # print(arr[:n])
    if temp >= 1:
        if arr[level][idx] < 1:
            ans[0] += 1
        arr[level][idx] = 1
        glassesFilled(n, (temp - 1)/2, level+1, idx, arr)
        glassesFilled(n, (temp - 1)/2, level+1, idx+1, arr)

    else:
        arr[level][idx] = t

    return


n, t = map(int, input().split())
arr = [[0]*i for i in range(1, 11)]
ans = [0]
glassesFilled(n, t, 0, 0, arr)
# print(arr[:n])
print(ans[0])