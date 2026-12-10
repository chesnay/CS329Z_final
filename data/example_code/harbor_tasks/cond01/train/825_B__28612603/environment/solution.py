m = []

for whatever in range (10):
    linp = input()
    m.append(list(linp))

def check(m):
    for i in range (10):
        for j in range (10):
            try:
                if (m[i][j:j+5] == ['.', 'X', 'X', 'X', 'X']) or (m[i][j:j+5] == ['X', '.', 'X', 'X', 'X']) or (m[i][j:j+5] == ['X', 'X', '.', 'X', 'X']) or (m[i][j:j+5] == ['X', 'X', 'X', '.' 'X']) or (m[i][j:j+5] == ['X', 'X', 'X', 'X', '.']):
                    print('YES')
                    return
            except:
                pass
            try:
                if ([m[i][j], m[i+1][j], m[i+2][j], m[i+3][j], m[i+4][j]] == ['.', 'X', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j], m[i+2][j], m[i+3][j], m[i+4][j]] == ['X', '.', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j], m[i+2][j], m[i+3][j], m[i+4][j]] == ['X', 'X', '.', 'X', 'X']) or ([m[i][j], m[i+1][j], m[i+2][j], m[i+3][j], m[i+4][j]] == ['X', 'X', 'X', '.' 'X']) or ([m[i][j], m[i+1][j], m[i+2][j], m[i+3][j], m[i+4][j]] == ['X', 'X', 'X', 'X', '.']):
                    print('YES')
                    return
            except:
                pass
            try:
                if ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['.', 'X', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', '.', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', '.', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', 'X', '.', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', 'X', 'X', '.']):
                    print('YES')
                    return
            except:
                pass
            try:
                for e in m:
                    e.reverse()
                if ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['.', 'X', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', '.', 'X', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', '.', 'X', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', 'X', '.', 'X']) or ([m[i][j], m[i+1][j+1], m[i+2][j+2], m[i+3][j+3], m[i+4][j+4]] == ['X', 'X', 'X', 'X', '.']):
                    print('YES')
                    return
            except:
                pass
            finally:
                for e in m:
                    e.reverse()
    print('NO')
    return

check(m)