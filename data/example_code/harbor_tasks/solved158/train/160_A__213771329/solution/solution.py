input();l=sorted(map(int,input().split()));p=k=0
while p<=sum(l):p+=l.pop();k+=1
print(k)