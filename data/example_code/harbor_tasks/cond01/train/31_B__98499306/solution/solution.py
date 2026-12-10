import re
a = input()
ans = re.findall(r'\w+@\w+$|\w+@.', a)
if ans and a.count('@') == len(ans):
    print(','.join(ans))
else:
    print('No solution')