x, y = map(int, input().split())
while True:
    # Ciel prefers large coins.
    a = min(2, x)
    x -= a
    b = min(22 - 10 * a, y)
    y -= b
    if 10 * a + b < 22:
        print('Hanako')
        break

    # Hanaka prefers small coins. 
    # Start by maximizing the number of large coins.
    a = min(2, x)
    x -= a
    b = min(22 - 10 * a, y)
    y -= b
    if 10 * a + b < 22:
        print('Ciel')
        break
    # Exchange large coins for small.
    while a > 0 and y >= 10:
        a -= 1
        y -= 10