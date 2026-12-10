a = input()


if a.count('Danil') == 1 and a.count('Alex') == 0 and a.count('Olya') == 0 and a.count('Slava') == 0 and a.count('Ann') == 0 and a.count('Nikita') == 0:
    print('Yes')
elif a.count('Danil') == 0 and a.count('Alex') == 0 and a.count('Olya') == 1 and a.count('Slava') == 0 and a.count('Ann') == 0 and a.count('Nikita') == 0:
    print('Yes')
elif a.count('Danil') == 0 and a.count('Alex') == 0 and a.count('Olya') == 0 and a.count('Slava') == 1 and a.count('Ann') == 0 and a.count('Nikita') == 0:
    print('Yes')
elif a.count('Danil') == 0 and a.count('Alex') == 0 and a.count('Olya') == 0 and a.count('Slava') == 0 and a.count('Ann') == 1 and a.count('Nikita') == 0:
    print('Yes')
elif a.count('Danil') == 0 and a.count('Alex') == 0 and a.count('Olya') == 0 and a.count('Slava') == 0 and a.count('Ann') == 0 and a.count('Nikita') == 1:
    print('Yes')
else:
    print('No')