from math import pi, sin
n , R , r=map(int,input().split())
print(['NO','YES'][ R >= r+r/sin(pi/n) or (n==1 and R>=r)])