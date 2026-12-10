s=input()
n_b,n_s,n_c=map(int,input().split())
p_b,p_s,p_c=map(int,input().split())
req_b=s.count("B")
req_s=s.count("S")
req_c=s.count("C")
r=int(input())
lo=0;hi=10**12;ans=0
while hi>=lo:
    mid=lo+(hi-lo)//2;t=r
    if (req_b>0 and req_b*mid>n_b):t-=(req_b*mid-n_b)*p_b
    if (req_s>0 and req_s*mid >n_s):t-=(req_s*mid-n_s)*p_s
    if (req_c>0 and req_c*mid>n_c):t-=(req_c*mid-n_c)*p_c
    if t>=0:lo=mid+1;ans=max(ans,mid)
    else:hi=mid-1
print(ans)