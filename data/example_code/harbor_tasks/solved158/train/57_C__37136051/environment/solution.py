import math
# 2nCn
def n2cn(n):
    f=1
    for i in range(1,2*n,2):
        f*=i
    return (2**n * f)//math.factorial(n)

n=input()
print(n2cn(n)-n)