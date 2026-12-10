import re
input()
s=input()
ans=list(map(lambda x:len(set(x)),re.split('[A-Z]',s)))
print(max(ans))