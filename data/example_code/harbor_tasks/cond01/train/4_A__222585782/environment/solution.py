w=int(input(""))
for i in range(0,100,2):
    if w==i and w!=0 and w!=2:
        print("yes")
        break
else:
    print("no")