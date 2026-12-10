__author__ = 'Rushil'

n = int(input().strip())
int_mins = list(map(int,input().strip().split(' ')))

#print(int_mins)

mat_arr = [False] * 100

for i in int_mins:
    mat_arr[i-1] = True

#for i,j in enumerate(mat_arr):
#    print(i,j)

b_count = 0

for i,j in enumerate(mat_arr):
    if not j:
        b_count += 1

        if b_count >= 15:
            print(i+1)
            break

    else:
        b_count = 0

    if i == 89:
        print(90)