x=input()
if x.find("7")==-1 and x.find("4")==-1:
    print("-1")
elif x.find("7")!=-1 and x.find("4")!=-1:
    print(len(x)+1)
elif x.find("7")!=1 or x.find("4")!=1:
    s=0
    for i in range (len(x)):
        if x[i]=="7" or x[i]=="4":
            s=s+1
    print (s//2)