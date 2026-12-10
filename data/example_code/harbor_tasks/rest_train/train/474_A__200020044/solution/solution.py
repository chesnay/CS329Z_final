s = 'qwertyuiopasdfghjkl;zxcvbnm,./'
ch= input()
m = 1
if ch=='R' : m=-1
s2 = input()
for i in s2:
    print(s[s.index(i)+m],end='')