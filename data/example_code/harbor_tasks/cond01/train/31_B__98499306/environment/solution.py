lista = input().split('@')


if lista[0] == '':
	print('No solution')
	exit()
	
for i in range(1,len(lista)-1,2):
	if(len(lista[i]) < 2):
		print('No solution')
		exit()
for i in range(len(lista)-2):
	print('{}@{}'.format(lista[i], lista[i+1][0]), end = ',')
	lista[i+1] = lista[i+1][1:]
print('{}@{}'.format(lista[-2], lista[-1]))