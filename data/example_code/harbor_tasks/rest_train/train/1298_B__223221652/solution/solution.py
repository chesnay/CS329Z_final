n=input()
l=input().split()[::-1]
print(len(set(l)))
print(*sorted(set(l),key=l.index,reverse=True))