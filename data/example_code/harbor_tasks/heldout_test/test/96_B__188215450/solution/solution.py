n = int(input())
a = [0]
i = 0
while True:
 k = a[i] 
 if k >= n and str(k).count('4') == str(k).count('7'):
  print(k)
  break  
 a+=[10*k+4 , 10*k+7]
 i+=1