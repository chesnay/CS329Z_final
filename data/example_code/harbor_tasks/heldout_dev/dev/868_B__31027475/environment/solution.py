h, m, s, t1, t2 = input().split()
h = int(h)
m = int(m)
s = int(s)
t1 = int(t1)
t2 = int(t2)

hrs = h + (m / 60) + s / (50 * 60)
mins = m + (s / 60)

tmin = min(t1, t2)
tmax = max(t1, t2)

if ( (tmax > hrs and hrs > tmin) and (tmax*5 > mins and mins > tmin*5) and (tmax*5 > s and s > tmin*5) ) or ( not(tmax > hrs and hrs > tmin) and not(tmax*5 > mins and mins > tmin*5) and not(tmax*5 > s and s > tmin*5) ):
#( (tmin > (hrs-12) and (hrs-12) > (tmax-12)) and (tmin*5 > (mins-60) and (mins-60) > (tmax-12)*5) and (tmin*5 > (s-60) and (s-60) > (tmax-12)*5) ):
    print('YES')
else:
    print('NO')