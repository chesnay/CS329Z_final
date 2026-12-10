import re
l=(x+'eon' for x in ['vapor','jolt','flar','esp','umbr','leaf','glac','sylv'])
input()
print(next(filter(re.compile(input()).fullmatch, l)))