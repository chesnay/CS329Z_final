def nums():
    return map(int, raw_input().split())
 
x1, y1 = nums()
x2, y2 = nums()
x3, y3 = nums()
 
d = (x2 - x1)*(y3 - y2) - (y2 - y1) * (x3 - x2)
if d < 0:
    print 'RIGHT'
elif d == 0:
    print 'TOWARDS'
else:
    print 'LEFT'