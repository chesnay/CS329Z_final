n =int(input())

for x in range(100):
  n+=1

  if len(str(n))==len(set(str(n))):
    print(n)
    break