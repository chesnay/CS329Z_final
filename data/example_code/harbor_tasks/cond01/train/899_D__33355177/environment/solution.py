#Max nine problem
n=int(input())
if n<=4:
    print(n*(n-1)//2)
    import sys
    sys.exit(0)
if len(set(str(n+(n-1))))==1:
    print(1)
else:
    l=len(str(n+n-1))
    #max 9's will be in a number from 0 to 8 and (l-1)*9
    count=0
    for i in range(0,8):
        p=int(str(i)+(l-1)*'9')
        if p>(2*n-1):
            continue
        #print("Finding answer for",p)
        if p<=(n+1):
            count += (p//2)
        elif n+1<p<=(2*n-1):
            count += 1+(2*n-1-p)//2
    print(count)