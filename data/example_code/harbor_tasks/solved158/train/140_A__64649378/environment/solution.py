1#r=r
n#r=r+r/sin(pi/n)
s[n,q,r]|q+1e-5>=n#r="YES"|1>0="NO"
main=interact$s.map read.words