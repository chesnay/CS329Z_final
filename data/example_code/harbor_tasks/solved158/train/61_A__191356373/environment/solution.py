p=input()
q=input()
a,b=int(p,2),int(q,2)
c=a^b
w=max(len(p),len(q))
x="{:02b}".format(c)
if len(x)<w:x='0'*(w-len(x))+x
print(x)