s,r=map(int,input().split())
print(2**(s^r).bit_length()-1)