a=[[0,*map(int,input().split()),0]for _ in[0]*3]
a=[[0]*5,*a,[0]*5]
dy=[0,-1,0,0,1]
dx=[0,0,-1,1,0]
for i in range(1,4):
  print(''.join([str(1-sum(a[i+y][j+x] for x,y in zip(dx,dy))%2)for j in range(1,4)]))