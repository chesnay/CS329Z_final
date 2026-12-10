import re
print('YES' if len(re.findall(r'Danil|Olya|Slava|Ann|Nikita', input())) == 1 else 'NO')