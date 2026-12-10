bl,br=map(int,input().split())
al,ar=map(int,input().split())
if bl-1<=ar<=2*bl+2 or br-1<=al<=2*br+2:
    print("YES")
else:
    print('NO')