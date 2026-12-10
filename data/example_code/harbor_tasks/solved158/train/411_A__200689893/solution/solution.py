import re
s=input()
print(["Too weak","Correct"][all([re.search(t,s) for t in ['.{5}','[a-z]','[A-Z]','\d']])])