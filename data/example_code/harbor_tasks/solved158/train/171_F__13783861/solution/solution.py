import sys
def main():
   nb=1000*1000
    
   tab=[True]*(nb+1)
   #sys.stdout.write("0\n1\n")
   premier = [2]
   tab[0]=False;
   tab[1]=False;
   for i in range(2,nb+1):
      if tab[i]:
         #print(i)
         j=i*i
         while j<nb+1:
            tab[j]=False
            j+=i
   cible=int(input())
   x=0
   for i in range(nb):
      if tab[i]:
         rev=int(str(i)[::-1])
         if (rev<nb and rev!=i and tab[rev]):
            x+=1
         if(x==cible):
            print(i)
            return
         
main()