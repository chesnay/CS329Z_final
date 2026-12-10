def abcd(pos1, pos2, count):
    # +1 +2
    x = pos2[0] + 1
    y = pos2[1] + 2
    if x < 9 and y < 9 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # +1 -2
    x = pos2[0] + 1
    y = pos2[1] - 2
    if x < 9 and y > 0 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # -1 +2
    x = pos2[0] - 1
    y = pos2[1] + 2
    if x > 0 and y < 9 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # -1 -2
    x = pos2[0] - 1
    y = pos2[1] - 2
    if x > 0 and y > 0 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # +2 +1
    x = pos2[0] + 2
    y = pos2[1] + 1
    if x < 9 and y < 9 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # +2 -1
    x = pos2[0] + 2
    y = pos2[1] - 1
    if x < 9 and y > 0 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # -2 +1
    x = pos2[0] - 2
    y = pos2[1] + 1
    if x > 0 and y < 9 and y != pos1[1] and x != pos1[0]:
        count -= 1

    # -2 -1
    x = pos2[0] - 2
    y = pos2[1] - 1
    if x > 0 and y > 0 and y != pos1[1] and x != pos1[0]:
        count -= 1

    return count

rook_pos = list(list(input().split())[0])
knight_pos = list(list(input().split())[0])

# map alphabets to numbers
d = dict()
d.update({'a': 1})
d.update({'b': 2})
d.update({'c': 3})
d.update({'d': 4})
d.update({'e': 5})
d.update({'f': 6})
d.update({'g': 7})
d.update({'h': 8})

rook_pos[0] = d.get(rook_pos[0])
knight_pos[0] = d.get(knight_pos[0])
rook_pos[1] = int(rook_pos[1])
knight_pos[1] = int(knight_pos[1])

new_knight_pos = 64
# Illegal positions - rook
new_knight_pos -= 15

new_knight_pos = abcd(rook_pos, knight_pos, new_knight_pos)

new_knight_pos -= 1
# get rid of rook unsafe spots

new_knight_pos = abcd(rook_pos, rook_pos, new_knight_pos)

print(new_knight_pos)