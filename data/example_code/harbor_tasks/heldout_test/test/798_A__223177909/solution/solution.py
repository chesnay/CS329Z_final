s=input()
c=sum(x!=y for x,y in zip(s,s[::-1]))
print(('NO','YES')[c==2or c==0 and len(s)%2])