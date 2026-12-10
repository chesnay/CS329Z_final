def solve(s):
    outside = s
    inside = ""
    while True:
        leftIndex = outside.find('(')
        if leftIndex < 0:
            break

        rightIndex = outside.find(')')
        inside += "_" + outside[leftIndex + 1:rightIndex]
        outside = outside[:leftIndex] + "_" + outside[rightIndex + 1:]

    return "{} {}".format(max(map(len, extractWords(outside))), len(extractWords(inside)))


def extractWords(part):
    return [word for word in part.split("_") if word]


if __name__ == "__main__":
    n = int(input())
    s = input()
    print(solve(s))