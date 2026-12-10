j=lambda:sum(map(int,input().split()))
print('YNEOS'[((j()+4)//5+(j()+9)//10)>j()::2])