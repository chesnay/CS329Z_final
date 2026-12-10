n=list(input())
if(n[::-1]==n):
    print("YES")
else:
    for i in n[::-1]:
        if(int(i)==0):
            n.pop()
            if(n==n[::-1]):
                print("YES")
                exit()
    print("NO")