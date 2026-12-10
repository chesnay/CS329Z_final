# /**
#  *     author: brownfox2k6
#  *    created: 16/05/2023 21:38:11 Hanoi, Vietnam
# **/

def solve():
    n = int(input())

    g = [[c for c in input()] for _ in range(n)]
    a = [[c for c in input()] for _ in range(n)]

    for _ in range(4):
        if g == a:
            return "Yes"

        if g == a[::-1]:
            return "Yes"

        if sum(g[i] == a[i][::-1] for i in range(n)) == n:
            return "Yes"
    
        g = [list(x[::-1]) for x in zip(*g)]
    
    return "No"

print(solve())