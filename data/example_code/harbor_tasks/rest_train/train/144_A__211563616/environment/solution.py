n=int(input())
b=list(map(int,input().split()))
if b[0]== max(b) and b[-1]==min(b):
    print(0)
elif len(b)==2 and b[1]== max(b) and b[0]==min(b):
    print(1)
elif n==3:
    q=[] 
    if b[0]==min(b) and b[-1]==min(b): 
         for i in b:
             if i not in q:
                 q.append(i)
         if q[0]== max(q) and q[-1]==min(q):
             print(0)
         elif len(q)==2 and q[1]== max(q) and q[0]==min(q):
             print(1)
    elif b[0]==max(b) and b[-1]==max(b):
        b.pop(0)
        
        if b[0]== max(b) and b[-1]==min(b):
            print(0)
        elif len(b)==2 and b[1]== max(b) and b[0]==min(b):
            print(1)
else:
    if min(b) !=b[-1]:
        while b.count(min(b)) >1:
                z=b.index(min(b))
                b[z] = max(b)-1
    v=len(b)-1 ; z=b.index(max(b)) ; a=b.index(min(b))
    if z<a:
        print((v-a)+(z-0))
    else:
        print(((v-a)+(z-0))-1)