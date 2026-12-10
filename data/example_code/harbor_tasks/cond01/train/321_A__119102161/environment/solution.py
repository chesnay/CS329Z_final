# https://codeforces.com/problemset/problem/321/A

def reachable(target, position, vector):
    x, y = vector
    dx = target[0] - position[0]
    dy = target[1] - position[1]

    if x == y == dx == dy == 0:
        return True

    if x == 0:
        if dx != 0:
            return False
        elif y != 0:
            return (dy % y == 0) and (dy / y >= 0)
    if y == 0:
        if dy != 0:
            return False
        elif x != 0:
            return (dx % x == 0) and (dx / x >= 0)

    return (dx / x == dy / y) and (dx / x >= 0)


def possible(target, moves, net):
    p = [0, 0]
    if reachable(target, p, net):
        return True
    for move in moves:
        if move == "U":
            p[1] += 1
        elif move == "D":
            p[1] -= 1
        elif move == "R":
            p[0] += 1
        elif move == "L":
            p[0] -= 1

        if reachable(target, p, net):
            return True

    return False


target = tuple(map(int, input().split()))
moves = input()

net = [0, 0]
for move in moves:
    if move == "U":
        net[1] += 1
    elif move == "D":
        net[1] -= 1
    elif move == "R":
        net[0] += 1
    elif move == "L":
        net[0] -= 1

if possible(target, moves, net):
    print("Yes")
else:
    print("No")