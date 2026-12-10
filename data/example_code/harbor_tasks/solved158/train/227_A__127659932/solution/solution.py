ax, ay = map(int, input().split())
bx, by = map(int, input().split())
cx, cy = map(int, input().split())
 
r = (bx-ax)*(cy-ay)-(by-ay)*(cx-ax)
 
if r==0: 
    print('TOWARDS')
elif r>0: 
    print('LEFT')
else: 
    print('RIGHT')