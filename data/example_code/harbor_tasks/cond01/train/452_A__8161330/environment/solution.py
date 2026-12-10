def solve():
    
    if n == 5:
        return 'vaporeon'
    if n == 3:
        return 'espeon'
    
    if (word[0] == 'j') or (word[1] == 'o') or (word[3] == 't'):
        return 'jolteon'
    if (word[0] == 'f') or ((word[1] == 'l') and (word[3] == 'r')):
        return 'flareon'
    if (word[0] == 'u') or (word[1] == 'm') or (word[2] == 'b'):
        return 'umbreon'
    if (word[0] == 'l') or (word[1] == 'e') or (word[3] == 'f'):
        return 'leafeon'
    if (word[0] == 'g') or (word[3] == 'c'):
        return 'glaceon'
    if (word[0] == 's') or (word[1] == 'y') or (word[3] == 'v'):
        return 'sylveon'

n = int(input())-3
word = input()[:-3]
print(solve())