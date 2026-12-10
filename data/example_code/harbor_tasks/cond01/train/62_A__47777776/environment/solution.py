bl,br=map(int,input().split())
al,ar=map(int,input().split())
if -1<=(al-br)<4 or -1<=(ar-bl)<4:
    print("YES")
else:
    print('NO')