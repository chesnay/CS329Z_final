v1,v2=map(int,input().split())
t,d=map(int,input().split())
if d==0: print(v1*t)
else:
    i=0
    while i<t:
        vm=i*d+v2
        if (t-1-i)==((vm-v1)//d + ((vm-v1)%d>0)) or (t-1-i)==((vm-v1)//d + ((vm-v1)%d>0))+1: break
        i+=1
    rs=v1;
    v=v1
    j=(vm-v1)//d+((vm-v1)%d>0)
    for k in range(j):
        v=v+d
        if v>vm: v=vm
        rs=rs+v
    if (i+j<t-1): rs=rs+vm
    for k in range(i):
        v=v-d
        rs=rs+v
    print(rs)