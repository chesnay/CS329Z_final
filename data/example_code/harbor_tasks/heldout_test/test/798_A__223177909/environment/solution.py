n = input()
nlist = list(n)
nnp = set(nlist)
unlist = list(nnp)
z = 0

for i in range(len(nlist)):
    nlist = list(n)
    unlist = list(nnp)
    unlist.remove(nlist[i])
    for x in range (len(unlist)):
        nlist[i] = unlist[x]
        nn = "".join(nlist)
        if nn == nn[::-1]:
            z = 1
            break

if z == 1:
    print("YES")
else:
    print("NO")