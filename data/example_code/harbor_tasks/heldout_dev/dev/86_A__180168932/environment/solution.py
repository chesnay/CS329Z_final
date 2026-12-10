#z=int(input()) 
import math

def functie(numar):
 stringul=str(numar)
 
 returnare=''
 for h in stringul:
  numar=int(h)
  output=9- numar
  returnare+=str(output)
 return int(returnare)
 
  

from decimal import *
for contorr in range(1):

  
 
 
 left,right=list(map(int, input().split()))
 
 
 min_left=math.floor(math.log(right,10))
 partial=int(10**min_left)
 
 #print(partial)
 
 media=(10**(min_left+1))//2
 #print(media)
 
 if media>=left and media<=right:
  answ=media
  
 else:
  
  if left>media:
   answ=left
  else:
   answ=right
   
 print(answ*functie(answ))