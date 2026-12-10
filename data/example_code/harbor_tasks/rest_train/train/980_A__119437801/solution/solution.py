a=input()
print('YNEOS'[len(a)%max(a.count('o'),1)>0::2])