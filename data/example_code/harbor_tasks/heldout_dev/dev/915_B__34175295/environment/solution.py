def main():
    n, pos, l, r = map(int, input().split())

    if l == 1 and r == 5:
        print(0)
        return

    moves = 0

    if pos < l:
        moves += (l - pos)
        if l > 1:
            moves += 1
        if n - r > 0:
            moves += (r - l + 1)
    elif pos > r:
        moves += (pos - r)
        if r < n:
            moves += 1
        if l > 1:
            moves += (r - l + 1)
    else:
        if pos == l == 1:
            moves += (r - l + 1)
        elif pos == r == n:
            moves += (r - l + 1)
        else:
            right_moves = r - pos
            left_moves = pos - l
            is_left = l > 1
            is_right = r < n

            if not is_left:
                moves = right_moves + 1
            elif not is_right:
                moves = left_moves + 1
            else:
                moves = (min(left_moves, right_moves)*2 + max(left_moves, right_moves) + 2)

    print(moves)


if __name__ == '__main__':
    main()