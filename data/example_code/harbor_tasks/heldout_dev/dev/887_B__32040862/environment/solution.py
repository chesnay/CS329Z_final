from sys import stdin


def inc(x):
    x[-1] += 1

    for i in range(len(x) - 1, 0, -1):
        if x[i] >= 10:
            x[i] = 0
            x[i - 1] += 1


def to_s(x):
    return "".join([str(d) for d in x if d > 0])



def have_cubes(x, nums):

    if len(nums) == 0:
        return False

    if len(x) == 1:
        for c in nums:
            if x[0] in c:
                return True
        return False
    else:
        for i, c in enumerate(nums):
            if x[0] in c:
                if have_cubes(x[1:], nums[:i] + nums[i + 1:]):
                    return True
        return False


def main():
    n = int(stdin.readline())

    nums = []
    for i in range(n):
        nums.append([int(t) for t in stdin.readline().split()])

    x = [0, 0, 0]

    res = "0"
    for i in range(1, 1000):
        inc(x)

        if i < 10:
            st = 2
        elif i < 100:
            st = 1
        else:
            st = 0

        
        if not have_cubes(x[st:], nums):
            break

        res = to_s(x)

    return res


if __name__ == "__main__":
    print(main())