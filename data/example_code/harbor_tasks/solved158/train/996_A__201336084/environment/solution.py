def bestSum(m):
    if m == 1000000000:
        return [-1]*10000000
    if m<0:
        return 0
    if m == 0:
        return []
    if memo[m] != -1:
        return memo[m]
    
    tmp = -1
    for i in bills:
        x = bestSum(m-i)
        if type(x) == list:
            x.append(i)
            if tmp == -1:
                tmp = x[:]
            elif len(x) < len(tmp):
                tmp = x[:]

    if tmp != -1:
        memo[m] = tmp
        return memo[m]
    
    memo[m] = 0
    return 0


m = int(input())
memo = [-1] * 10000
bills = [100,20,10,5,1]

ans = bestSum(m)
print(len(ans))