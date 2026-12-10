import sys


masks = [1, 2, 3, 4, 6, 7, 8, 9, 16, 17, 18, 24, 32, 34, 36, 48, 56, 64, 68, 96, 112, 120, 128, 136, 137, 256, 264, 272, 274, 384, 512, 528, 529, 544, 548, 768, 896, 1024, 1056, 1058, 1088, 1536, 1792, 1920, 2048, 2112, 2116, 3072, 3584, 3840, 3968, 4096, 4224, 4352, 4368, 4370, 8192, 8448, 8456, 8704, 8736,
         8740, 12288, 16384, 16896, 16912, 16913, 17408, 17472, 24576, 28672, 32768, 33792, 33824, 33826, 34816, 49152, 57344, 61440, 65536, 69632, 69760, 73728, 74240, 74272, 74276, 131072, 139264, 139520, 139528, 147456, 148480, 148544, 196608, 262144, 278528, 279040, 279056, 279057, 294912, 296960, 393216, 458752]
init_status = 0


def read_input():
    global init_status
    readline = sys.stdin.readline
    buf = []
    for _ in range(5):
        buf.extend(readline().strip().split(' '))
    for i in range(19):
        if buf[i] == 'O':
            init_status |= 1 << i


def solve():
    global masks
    masks = [m for m in masks if m | init_status == init_status]
    dp = [False] * (2 ** 19)
    for i in range(init_status + 1):
        if dp[i]:
            continue
        for mask in masks:
            if mask & i > 0:
                continue
            dp[i | mask] = True
    return dp[init_status]


read_input()
if solve():
    print('Karlsson')
else:
    print('Lillebror')