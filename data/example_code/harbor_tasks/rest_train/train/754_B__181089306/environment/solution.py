from sys import exit

def checkWinner(board, winner):
    for i in range(4):
        if board[i] in winner:
            print("YES")
            exit()

def checkDiagonal(board):
    diagonals = [
                [board[1][0], board[2][1], board[3][2]],[board[0][0], board[1][1], board[2][2]],
                [board[1][1], board[2][2], board[3][3]],[board[0][1], board[1][2], board[2][3]],
                [board[0][2], board[1][1], board[2][0]],[board[3][0], board[2][1], board[1][2]],
                [board[2][1], board[1][2], board[0][3]],[board[3][1], board[2][2], board[1][3]]
                ]
    diagonalWinner = [['x', 'x', '.'], ['x', '.', 'x'], ['.', 'x', 'x']]
    for i in range(8):
        if diagonals[i] in diagonalWinner:
            print("YES")
            exit()

board = [[],[],[],[]]
winner = [
        ['o', '.', 'x', 'x'],['.', '.', 'x', 'x'],
        ['o', 'x', '.', 'x'],['.', 'x', '.', 'x'],
        ['x', 'x', '.', 'o'],['x', 'x', '.', '.'],
        ['x', '.', 'x', 'o'],['x', '.', 'x', '.'],
        ['x', '.', 'x', 'x'],['x', 'x', '.', 'x']
        ]
for i in range(4):
    board[i] = list(input())
checkWinner(board, winner)
trans = [[board[j][i] for j in range(4)] for i in range(4)]
checkWinner(trans, winner)
checkDiagonal(board)
print("NO")