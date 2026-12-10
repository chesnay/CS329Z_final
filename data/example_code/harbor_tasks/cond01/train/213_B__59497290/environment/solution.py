n = int(input())
dig= [int(x) for x in input().split(' ')]

def combinatoria(n,k):
  r=1
  if(k<n-k):
    k=n-k
  for i in range(k+1,n+1):
    r*=i
  for i in range(2,n-k+1):
    r/=i;
  return r%1000000007
def dp(tam,i):
  suma=0;
  if(i==0):
    for j in range (dig[0],tam+1):
      suma+=(dp(tam-j,1)*combinatoria(tam-1,j))%1000000007
    return suma
  elif(i==9):
    return tam>=dig[9]
  for j in range(dig[i],tam+1):
    suma+=(dp(tam-j,i+1)*combinatoria(tam,j))%1000000007
  return suma;

aux=sum(dig)
suma=0
for i in range(aux,n+1):
  suma+=dp(i,0);
print(suma%1000000007)