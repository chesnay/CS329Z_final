k=int(input())
inp=list(map(int,input().split()))
c=cnst=d=0
ic=cst=dc=ic_cst=ic_dc=ic_dc_ic=cst_ic=dc_cst=False
rlt="NO"
if k>1:
  for i in range(len(inp)-1):
    if (not cst) and (not dc) and inp[i]<inp[i+1]:
      c+=1
      ic=True
      rlt="YES"
    elif (not dc) and inp[i]==inp[i+1]:
      cnst+=1  
      cst=True 
      rlt="YES"   
    elif inp[i]>inp[i+1]:
      d+=1    
      dc=True
      rlt="YES"
    elif ic and inp[i]==inp[i+1]:
      ic_cst=True
      rlt="YES"
    elif (not dc) and ic and inp[i]>inp[i+1]:
      ic_dc=True 
      rlt="YES" 
    elif cst and inp[i]<inp[i+1]:
      cst_ic=True  #NO
      rlt="NO"
      break
    elif dc and inp[i]==inp[i+1]:
      dc_cst=True #NO
      rlt="NO"
      break
    elif dc and inp[i]<inp[i+1]:
      dc_ic=True #NO
      rlt="NO"
      break  
    elif ic and dc and inp[i]<inp[i+1]:
      ic_dc_ic=True #NO
      rlt="NO"
      break  
else:
  rlt="YES"      

#print(ic,cst,dc,ic_cst,ic_dc,ic_dc_ic,cst_ic,dc_cst,"cnst",cnst,"ic",c,"dc",d)
print(rlt)