from sys import stdin
str = stdin.readline()
l = len(str)

e = str.index('e')
a = str[0]
b =int( str[(e+1):l] )
d = str[2:(e)]

if(a == '0'  and d != '0' and b == 0):
    newstr = str[0] + '.' + d[0:e]
elif(a == '0' and d == '0' and b == 0):
    newstr = '0'
elif(b < len(d)):
    newstr = str[0] + d[0:b] + '.' + d[b:e]
elif(b == len(d)):
    newstr = str[0] + d[0:e]
else:
    newstr = str[0] + d[0:e] + ('0')*(b-len(d))
print(newstr)