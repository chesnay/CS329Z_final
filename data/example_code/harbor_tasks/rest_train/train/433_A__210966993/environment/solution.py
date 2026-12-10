n = int(input())
weights = list(map(int,input().split()))

if sum(weights)%200==0:
    if len(weights)>1:
        if len(weights)%2==0:
            print("YES")
        elif sum(weights)%400==0:
            print("YES")
        else:
            print("NO")
    else:
        print("NO")
else:
    print("NO")