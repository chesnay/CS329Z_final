n = int(input())
teams = []
for i in range(0,n):
    teams.append(list(map(int,input().split(' '))))

sum = 0

for x in teams:
    for y in range(teams.index(x)+1 , n):
        if x[0] == teams[y][1] : sum+=1
        if x[1] == teams[y][0] : sum+=1

print(sum)