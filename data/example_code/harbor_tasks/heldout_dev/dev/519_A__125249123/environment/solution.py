q={"q":9, "r":5, "b":3, "k":3, "p":1}
res=0
for j in range(8):
    c=input()
    for k in c:
        if k.lower() in q:
            res+=[1, -1][k==k.lower()]*q[k.lower()]
if res>0:
    print("White")
elif res<0:
    print("Black")
else:
    print("Draw")