s=[int(c)for c in input()]
h=1
for i in range(1,len(s)):
  if abs(s[i]-s[i-1])>1:h=0;break
w=[1]*10
for v in s[1:]:
  t=w[:]
  w=[0]*10
  for d in range(10):
    q,r=divmod(v+d,2)
    w[q]+=t[d]
    if r>0:w[q+1]+=t[d]
print(sum(w)-h)