v='aouie'
s=input()+'b'
print(('NO','YES')[all(x in v+'n'or y in v for x,y in zip(s,s[1:]))])