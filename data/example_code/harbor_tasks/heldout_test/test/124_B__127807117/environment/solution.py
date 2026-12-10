def gerar_lista(d):
	l = []
	for i in range(n):
		v = 0
		for j in range(k):
			v += d[j][i] * (10**(k-1-j))
		l.append(v)
	return l

def copia(d1, d2):
	for i in range(len(d1)):
		d2[i] = d1[i]

n, k = list(map(int, input().split()))
d = {}

for i in range(n):
	x = input()
	for j in range(k):
		try:
			d[j].append(int(x[j]))
		except:
			d[j] = [int(x[j])]

m = 0
for i in range(1, k):
	if max(d[i])-min(d[i]) < max(d[m])-min(d[m]):
		m = i

aux = d[0]
d[0] = d[m]
d[m] = aux

lista = gerar_lista(d)
dif = max(lista) - min(lista)

for i in range(1, k-1):
	opt = dif
	ind = i
	for j in range(i+1, k):
		d_aux = {}
		copia(d, d_aux)
		aux = d_aux[i]
		d_aux[i] = d_aux[j]
		d_aux[j] = aux
		lista = gerar_lista(d_aux)
		atual = max(lista) - min(lista)
		if atual < opt:
			opt = atual
			ind = j
	if opt < dif:
		aux = d[i]
		d[i] = d[ind]
		d[ind] = aux
		dif = opt

print(dif)