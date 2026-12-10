if __name__ == '__main__':
    r, g , b = [int(x) for x in input().split()]
    tf = 30
    r = r - 2
    while True:
        g -=2
        tf += 1
        if r <= 0 and g <= 0 and b <= 0:
            break
        b -=2
        tf += 1
        if r <= 0 and g <= 0 and b <= 0:
            break
        r -=2
        tf += 1
        if r <= 0 and g <= 0 and b <= 0:
            break
    print(tf)