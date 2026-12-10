M,N = map(int,input().split(" "))
domino = 2
area = M*N
if area > domino:
    print(area//domino)
else:
    print(0)