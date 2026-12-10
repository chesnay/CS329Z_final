t = input(); n = input()
A = [0]*len(t)
n = n.replace("5","2")
n = n.replace("9", "6")
t = t.replace("5","2")
t = t.replace("9", "6")

while True:
    cont = 0
    for i in range(len(t)):
        for j in range(len(n)):
            if t[i] == n[j]:
                A[i] = A[i] + 1
                n = n.replace(t[i], "N", 1)
                break
            else:
                cont = cont + 1
        if cont==len(n):
            break
    if cont==len(n):
        break
                
print(min(A))