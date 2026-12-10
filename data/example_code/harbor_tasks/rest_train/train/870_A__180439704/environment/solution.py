def solve():
    n,m = map(int,input().split())
    a = [int(i) for i in input().split()]
    b = [int(i) for i in input().split()]
    t = []
    for i in a:
        if i in b:
            t.append(i)

    if len(a) == 1:
        if a[0] in b:
            print(a[0])
            return
        else:
            if a[0]>min(b):
                print(int(str(min(b))+ str(a[0])))
                return
            print(int(str(a[0])+str(min(b))))
            return

    elif len(b) == 1:
        if b[0] in a:
            print(b[0])
            return
        else:
            if b[0]>min(a):
                print(int(str(min(a)) + str(b[0])))
                return
            print(int(str(b[0]) + str(min(a))))
            return
    else:
        a1,a2 = min(a),min(b)
        if a1==a2:
            print(a1)
            return
        else:
            ans = 0
            if len(t) == 0:
                if a1 == a2:
                    print(a1)
                    return
                else:
                    if a1 > a2:
                        print(int(str(a2) + str(a1)))
                        return
                    else:
                        print(int(str(a1) + str(a2)))
                        return
            for i in t:
                l = i
                if a1>a2:
                    ans = min(l,(int(str(a2) + str(a1))))
                else:
                    ans = min(l,int(str(a1) + str(a2)))
            print(ans)
            return
# t = int(input())
# for _ in range(t):
solve()