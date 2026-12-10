T = input()
T = T.split()
T = [int(x) for x in T]
for i in range(1,T[0]+1):
    if i == 2 :
        print('.'*(T[1]-1) + '#')
    elif i%2 == 0 and i%3 == 0:
        print('.'*(T[1]-1) + '#')
    elif i%2 == 0 and not(i%3 == 0):
        print('#' + '.'*(T[1]-1))
    else:
        print('#'*(T[1]))