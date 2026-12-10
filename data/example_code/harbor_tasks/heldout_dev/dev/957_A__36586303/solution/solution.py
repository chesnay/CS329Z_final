import re
f=re.search
input()
s=input()
print('No'if f('CC|MM|YY',s)or not
f(r'^\?|\?\?|\?$|(C|M|Y)\?\1',s)else'Yes')