for i in range(8):
 a=input()
 if (a.count("WW" or "BB")>0) or a[0]==a[-1]:
     print("NO")
     exit()
print("YES")