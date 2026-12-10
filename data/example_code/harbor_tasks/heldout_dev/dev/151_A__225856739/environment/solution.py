n, k, l, c, d, p, nl, np = map(int, input().split())
ndrinks = k*l//nl
nlime = c*d
nsalt = p//np
zz = sorted([ndrinks, nlime, nsalt])
if zz[0] == ndrinks:
	print(ndrinks//n)
if zz[0] == nlime:
	print(nlime//n)
if zz[0] == nsalt:
	print(nsalt//n)