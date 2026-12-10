s = str(input())

s = s.replace(' ', '')
s = s.replace('?','')
if s.endswith('e') or s.endswith('i') or s.endswith('o') or s.endswith('u') or s.endswith('y') or s.endswith('a'):
    print('YES')
elif s.endswith('E') or s.endswith('I') or s.endswith('O') or s.endswith('U') or s.endswith('Y') or s.endswith('a'):
    print('YES')
else:
    print('NO')