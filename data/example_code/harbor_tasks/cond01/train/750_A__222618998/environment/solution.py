time = [5,15,30,50,75,105,140,180,225]
n , k = map(int, input().split())

TIMEOFCONTEST = 240

timeForQuestion = TIMEOFCONTEST - k

for x in range(n+1):
    if timeForQuestion < time[x] or x == n:
        print(x)
        break