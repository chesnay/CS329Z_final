n=int(input())
s="byte"
if n>127:s="short"
if n>32767:s="int"
if n>=2**31:s="long"
if n>=2**63:s="BigInteger"
print(s)