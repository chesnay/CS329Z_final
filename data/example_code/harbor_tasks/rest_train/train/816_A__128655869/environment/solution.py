a=input()
c=a[:2:]
mi=a[3::]
ch=c[::-1]
mi=int(mi)
ch=int(ch)
c=int(c)
if ch==mi:
    print(0)
elif ch==32:
    print(60-mi)
elif 6<=c<=9 or (c==5 and  mi>ch):
    print(601-(c*60+mi))
elif 16<=c<=19 or (c==15 and ch<mi):
    print(1202-(c*60+mi))
else:
    if mi<ch:
        print(ch-mi)
    elif ch<mi:
        print((60-mi)+ch+10)