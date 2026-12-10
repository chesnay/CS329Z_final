def handle() -> str:
    input()
    values = [s for s in input().split(" ")]
    ones = [i for i, v in enumerate(values) if v == "1"]
    if len(ones) == 1:
        return "1"

    total = 1

    for i in range(len(ones) - 1):
        total *= ones[i + 1] - ones[i]
    return total

print(handle())