x=input("").split(" ")
count=0
flag=0
for i in range (0,4):
    for j in range(i+1,4):
        if(int(x[i])==int(x[j]) and count<3):
            # print(i,j)
            count +=1
            flag+=1
        if (flag>1):
            count-=1
    flag=0
print (count)