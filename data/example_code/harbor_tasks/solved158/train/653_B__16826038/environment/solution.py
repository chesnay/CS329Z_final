ch=input()
d=ch.split()
n=int(d[0])
q=int(d[1])
A=[]
B=[]
NUM=0
the=[]
for i in range(q):
    c=input()
    d1=c.split()
    A.append(d1[0])
    B.append(d1[1])
    if d1[1]=="a":
        NUM+=1
        the.append(d1[0])
if n==2:
    print(NUM)
if n==3:
    pr=0
    st=[]
    for i in the:
        st.append(i[0])
    for i in range(q):
        if B[i] in st:
            pr+=1
    print(pr)
if n==4:
    pr=0
    st=[]
    st1=[]
    for i in the:
        st.append(i[0])
    for i in range(q):
        if B[i] in st:
            pr+=1
            st1.append(A[i][0])
    for i in range(q):
        if B[i] in st1:
            pr+=1
    print(pr)
            
if n==5:
    pr=0
    st=[]
    st1=[]
    st2=[]
    for i in the:
        st.append(i[0])
    for i in range(q):
        if B[i] in st:
            pr+=1
            st1.append(A[i][0])
    for i in range(q):
        if B[i] in st1:
            pr+=1
            st2.append(A[i][0])
    for i in range(q):
        if B[i] in st2:
            pr+=1
    print(pr)
if n==6:
    pr=0
    st=[]
    st1=[]
    st2=[]
    st3=[]
    for i in the:
        st.append(i[0])
    for i in range(q):
        if B[i] in st:
            pr+=1
            st1.append(A[i][0])
    for i in range(q):
        if B[i] in st1:
            pr+=1
            st2.append(A[i][0])
    for i in range(q):
        if B[i] in st2:
            pr+=1
            st3.append(A[i][0])
    for i in range(q):
        if B[i] in st3:
            pr+=1
    print(pr)