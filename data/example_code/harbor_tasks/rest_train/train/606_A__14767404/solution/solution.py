s=sum([min((int(x)-int(y))//2,int(x)-int(y)) for x,y in zip(input().split(' '),input().split(' '))])
print('YNEOS'[int(s<0)::2])