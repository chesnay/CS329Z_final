_=input
a,b=zip(*[_().split()for y in'_'*int(_())])
print(sum(a.count(x)for x in b))