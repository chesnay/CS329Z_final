import math

def func():
  cx, cy, tx, ty = map(int,input().split())

  px, py = map(int,input().split())

  if (tx - cx) % px != 0 or (ty - cy )% py != 0:
    print("NO")
    return
    
  if cx == tx and cy == ty:
    print("YES")
    return
    
  m1 = math.floor((tx - cx)/px)
  m2 = math.floor((ty - cy/py))
  menor = 0
  if m1 < m2:
    menor = m1
  else:
    menor = m2

  #print(menor)

  cx = cx + px * menor
  cy = cy + py * menor

  maior_dist = 0
  passo = 0
  if abs(tx - cx) > abs(ty - cy):
    maior_dist = abs(tx - cx)
    passo = px
  else:
    maior_dist = abs(ty - cy)
    passo = py

  #print(maior_dist)
  vai_volta = maior_dist/passo
  if vai_volta % 2 == 0:
    print("YES")
    return
  else:
    print("NO")
    return

func()