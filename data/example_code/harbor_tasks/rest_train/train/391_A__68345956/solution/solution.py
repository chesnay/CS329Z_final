from itertools import groupby
print(sum([1 for i,j in groupby(input()) if len(list(j))%2==0]))