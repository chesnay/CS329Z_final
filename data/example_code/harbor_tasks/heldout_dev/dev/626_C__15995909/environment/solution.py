# You lost the game.
n, m = map(int, input().split())

deux = n*2
trois = m*3

six = min(deux, trois)//6

while six:
    six -= 1
    if deux + 2*six <= trois + 3*six:
        deux += 2
        if deux % 3 == 0:
            deux += 2
    else:
        trois += 3


print(max(deux, trois))