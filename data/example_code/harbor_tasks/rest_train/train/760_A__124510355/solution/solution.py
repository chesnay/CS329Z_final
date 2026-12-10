a=[30,31]*9
a[2]=28
a[8:]=[31,30]*3
m,d=map(int,input().split())
print(1--(a[m]+d-8)//7)