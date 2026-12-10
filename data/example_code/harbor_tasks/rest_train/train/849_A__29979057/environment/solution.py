#A
def solution():
    n = int(input())
    a = [int(i) for i in input().split()]
    
    if a[0] % 2 == 0 or a[n - 1] % 2 == 0:
        print('No')
        return
    
    if n % 2 != 0:
        print('Yes')
        return
    
    for i in range(0, n - 3):
        if a[i] % 2 == 1 and a[i + 1] % 2 == 1:
            j = i + 1
            while j < n - 2:
                if a[j] % 2 == 1 and a[j + 1] == 1:
                    k = j + 1
                    if (n - k) % 2 == 1:
                        print('Yes')
                        return
                j += 1
            
    
    print('No')
    return

solution()