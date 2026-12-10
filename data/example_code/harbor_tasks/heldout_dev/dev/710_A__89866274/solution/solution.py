s=input()
x=(ord(s[0])-97)%7
y=(int(s[1])-1)%7
print(8-3*(x*y==0)-2*(x+y==0))