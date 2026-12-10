# LUOGU_RID: 111608611
import math  
  
N = 1e6 + 5  
prime = [0] * (N + 1)  
  
def init():  
    prime[0] = 0  
    prime[1] = 1  
    for i in range(2, N + 1):  
        if (!prime[i]):  
            for j in range(i * 2, N + 1, i):  
                prime[j] = 1  
    for i in range(1, N + 1):  
        prime[i] = prime[i - 1] + (!prime[i])  
  
def check(l, a, b):  
    for i in range(a + l - 1, b + 1):  
        if (prime[i] - prime[i - l] < k):  
            return False  
    return True  
  
a, b, k = map(int, input().split())  
l, r = 0, b - a + 1  
while l < r:  
    mid = (l + r) // 2  
    if check(mid, a, b):  
        r = mid  
    else:  
        l = mid + 1  
  
if l == b - a + 1:  
    if check(l, a, b):  
        print(l)  
    else:  
        print("-1")  
else:  
    print(l)