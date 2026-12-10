a=int(input())
if a<4:
        if (a==1 or a==2):
                print("YES")
        else:
                print("NO")
else:
        if (a%4==0 and a%3!=0):
                print("YES")
        else:
                print(" NO")