x = int(input())
text = input()
z = len(text)
p = text.count("U")
q = text.count("R")
y = text.replace("RU", "UR")
a = y.replace("UR", "D")
n = len(a)
if "UR" or "RU" in text:
  if p==q:
    print(n-2)
  elif p!=q:
    print(n)
elif "UR" or "RU" not in text:
  print(z)