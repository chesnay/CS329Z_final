input()
i=input()
a=lambda c:i.count(c)
print(min(a('U'),a('D'))*2+min(a('L'),a('R'))*2)