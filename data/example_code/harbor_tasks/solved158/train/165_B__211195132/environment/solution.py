numlines, k=map(int, input().split())

l=0
r=numlines
while (r-l)>1:
    m=(r+l)//2
    i=0
    writtenlines=0
    while m//k**i>0:
        writtenlines+=m//k**i
        i+=1
    #print(l, m, r, writtenlines)
    if writtenlines<numlines:
        l=m
        #print("Moving l to m\n")
    else:
        r=m
        #print("Moving r to m\n")
print(m)