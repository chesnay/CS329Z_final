def divid_num(n,l,r):
    x=2*(pow(2,len(bin(n)[3:]))-1)+1
    mid=x//2
    if n == 1:
        return [1]
    elif n == 0:
        return [0]

    if r<mid:
        return divid_num(n//2,l,r)
    elif r==mid:
        return divid_num(n//2,l,r)+[n%2]
    elif l>mid:
        return divid_num(n//2,l-mid-1,r-mid-1)
    elif l==mid:
        return [n%2]+divid_num(n//2,l-mid-1,r-mid-1)
    else:
        return divid_num(n//2,l,mid-1)+[n%2]+divid_num(n//2,0,r-mid-1)


s=input()
a=s.split(' ')
n=int((a[0]))
l=int((a[1]))-1
r=int((a[2]))-1
res=divid_num(n,l,r)
print(res.count(1))