n, k =map(int,input().split())
answer = 0
if k > 1:
    answer += n*(n-1)//2
if k > 2:
    answer += n*(n-1)*(n-2)//3
if k > 3:
    answer += n*(n-1)*(n-2)*(n-3)
    answer //= 2
print(int(answer+1))