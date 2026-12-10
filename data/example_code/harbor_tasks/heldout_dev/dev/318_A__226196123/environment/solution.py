(n,k)=map(int,input().split(' '))
if n%2==0:
    
        if k<=n//2:
            print(1+(2*(k-1)))
        else:
            print(2*(k-(n//2)))
else:
     
    if k<=(n//2)+1:
        print(1+(2*(k-1)))
    else:
        print(2*(k-(k//2)-1))