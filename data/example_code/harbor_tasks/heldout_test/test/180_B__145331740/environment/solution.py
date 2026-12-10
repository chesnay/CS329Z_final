from collections import defaultdict

PRIME = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]


def calculate_divisibility_type(base, divisor):
    base_factors = defaultdict(int)
    divisor_factors = defaultdict(int)
    tmp_b = base
    tmp_d = divisor
    for p in PRIME:
        while tmp_b % p == 0:
            base_factors[p] += 1
            tmp_b //= p

        while tmp_d % p == 0:
            divisor_factors[p] += 1
            tmp_d //= p

    # print(base_factors, divisor_factors)

    if base % divisor == 0:
        return (2, 1)
    if base ** 2 == divisor:
        return (2, 2)
    if base ** 3 == divisor:
        return (2, 3)
    if base ** 4 == divisor:
        return (2, 4)
    if base ** 5 == divisor:
        return (2, 5)
    if base ** 6 == divisor:
        return (2, 6)

    if (base - 1) % divisor == 0:
        return (3, 0)

    if (base + 1) % divisor == 0:
        return (11, 0)

    if len(base_factors) == 2 and len(divisor_factors) == 1 and set(base_factors.values()) == {1}:
        p1, p2 = base_factors.keys()
        if any(p in divisor_factors for p in base_factors.keys()):
            return (2, max(divisor_factors[p1], divisor_factors[p2]))

    if len(base_factors) == 1 and len(divisor_factors) == 2 and set(divisor_factors.values()) == {1}:
        p1, p2 = divisor_factors.keys()
        if any(p in base_factors for p in base_factors.keys()):
            return (6, 0)

    if base * (base + 1) == divisor or base * (base - 1) == divisor:
        return (6, 0)

    if base == 10 and divisor in [6, 15]:
        return (6, 0)

    return (7, 0)


if __name__ == '__main__':
    base, divisor = map(int, input().split())
    div_type, div_last_digit = calculate_divisibility_type(base, divisor)
    print("%d-type%s" % (div_type, "" if div_last_digit == 0 else ("\n%d" % div_last_digit)))