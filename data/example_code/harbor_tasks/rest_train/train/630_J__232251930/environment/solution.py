arr=[2520,5040]
while arr[-1]<=4000:
    boss=arr[-1]
    for i in range(len(arr)-1):
        arr.append(arr[i]+boss)
def c(arr, n):
    for i in range(len(arr)):
        if arr[i]>n:
            return arr[:i]
    return arr
n=int(input())
print(len(c(arr,n)))