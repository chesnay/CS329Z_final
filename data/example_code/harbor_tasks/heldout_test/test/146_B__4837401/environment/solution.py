x, y = map(int, input().split())
x += 1
l = len(str(x)) + 1
k = 10 ** (l + 1)

def f(x, y, s):
    if len(s) > l: return k
    if y:
        a, b, x = x % 10, y % 10, x // 10
        return min(f(x + int(a > b), y // 10, str(b) + s), f(x, y, str(a) + s))
    return int(''.join('8' if i == '7' else '5' if i == '4' else i for i in str(x)) + s)
        
print(f(x, y, ''))