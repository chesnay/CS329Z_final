s = input()
if s.find('h', 0, 99)<s.find('e', s.find('h', 0, 99), 99) < s.find('l', s.find('e', s.find('h', 0, 99), 99), 99) < s.find('l', s.find('l', s.find('e', s.find('h', 0, 99), 99), 99)+1, 99) < s.find('o', s.find('l', s.find('l', s.find('e', s.find('h', 0, 99), 99), 99)+1, 99),99):
    print('YES')
else:
    print('NO')