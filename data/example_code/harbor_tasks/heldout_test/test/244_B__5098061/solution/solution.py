def findNum(num):
  if 0 < num <= n:
    s.add(num)
    num*=10
    findNum(num+x)
    findNum(num+y)

n = int(input())
s = set()
for x in range(10):
  for y in range(10):
    findNum(x)

print(len(s))