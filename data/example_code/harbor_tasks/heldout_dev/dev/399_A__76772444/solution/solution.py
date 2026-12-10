n,p,k=map(int,input().split())
if p-k>1:print("<<",end=" ")
for f in range(max(1,p-k),min(n,p+k)+1):print(f if f!=p else"("+str(f)+")",end=" ")
if p+k<n:print(">>")