t,s,x = map(int,input().split(' '))
if x>=t and (x-t)%s == 0:
    print('YES')
elif x>=t+1 and (x-t-1)%s == 0 and x>s:
    print('YES')
else:
    print('NO')