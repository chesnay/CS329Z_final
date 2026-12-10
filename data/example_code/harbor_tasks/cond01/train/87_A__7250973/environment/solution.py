i = input().split()
a = int(i[0])
b = int(i[1])

if a-1 > b:
    print("Masha")
elif b-1 > a:
    print("Dasha")
else:
    print("Equal")