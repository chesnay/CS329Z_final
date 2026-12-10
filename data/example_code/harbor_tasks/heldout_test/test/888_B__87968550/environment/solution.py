def robot(string):
    if "U" in string and "D" not in string:
        return 0
    if "D" in string and "U" not in string:
        return 0
    if "R" in string and "L" not in string:
        return 0
    if "L" in string and "R" not in string:
        return 0
    else:
        return min(string.count("U"),string.count("D"))*2 +min(string.count("R"),string.count("L"))*2

t=int(input())
print(robot(input()))