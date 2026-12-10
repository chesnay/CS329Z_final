n, m = map(int, input().split())
a = list(map(int, input().split()))

def find_max(a, m):
    max_val = 0
    for i in range(len(a)):
        asum = 0
        for j in range(i, len(a)):
            asum += a[j]
            max_val = max(max_val, asum%m)
            if max_val == m-1:
                return max_val
    return max_val

print(find_max(a, m))