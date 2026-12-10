arr = list(map(int, input().split()))
arr.sort()
count = sum(arr) // 3

if (arr[-1] > 2*count):
    print(sum(arr[:-1]))

else:
    print(count)