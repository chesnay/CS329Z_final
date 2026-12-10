num = list(input())
if len(num) == 1:
    print(num[0])
elif num[1:] != "9"*(len(num)-1):
    if num[1:] == list("8"+"9"*(len(num)-2)):
        print("".join(num))
    elif "9" in num:
        finished = False
        for i in range(len(num)):
            if num[i] != "9" and not finished and i != 0:
                num[i-1] = "8"
                num[i] = "9"
                finished = True
            elif i != 0:
                num[i] = "9"
        print("".join(num))
    else:
        print(int(str(int(num[0])-1)+"9"*(len(num)-1)))
else:
    print("".join(num))