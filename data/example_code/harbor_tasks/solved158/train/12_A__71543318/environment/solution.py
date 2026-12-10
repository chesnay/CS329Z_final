grid = [input() for _ in range(3)]

if(grid[0][0] == grid[2][2] and grid[0][2] == grid[2][0] and grid[1][0] == grid[1][2] and grid[1][0] == grid[1][2]):
	print('YES')
else:
	print('NO')