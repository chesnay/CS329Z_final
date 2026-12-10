n = int(input())
a = str(input())
def pan(c,arr):
    sum1 = 0
    sum2 = 0
    for i in range(len(a)//2):
        sum1 = int(a[i])+sum1
        sum2 = int(a[len(a)-1-i])+sum2
        if a[i] =="4" or a[i] =="7" and a[len(a)-1-i] == "4" or a[len(a)-1-i] == "7":
            continue
        else:
            return False
    if sum1 != sum2:
        return False
    else:
        return True
if pan(n,a):
    print("YES")
else:
    print("NO")