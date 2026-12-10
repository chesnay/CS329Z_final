k=int(input())+2
ar=[1]*k
for i in range(2,k):
    for j in range(i*i,k,i):
        ar[j]=2
print(len(set(ar[2:])))
print(*ar[2:])