number,k = map(str,input().split())
last = number[-1]
l_int = int(last)
n_int = int(number)
k_int = int(k)
if l_int != 0:
  def subtract_wrong(number, n):
    count = 0
    while number > 0 and count < (n):
      if number % 10 == 0:
        number = number // 10
      else:
        number -= 1
      count += 1
    print(number)
  subtract_wrong(n_int,k_int)
elif l_int == 0:
  for i in range(k_int):
      n_int = n_int//10
  print(n_int)