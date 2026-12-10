#from collections import Counter
#import math
count_time=0
if count_time:
    import time
    start_time = time.time()
#------------------------------------------

p=input()
j=0
ok=False
for i in p:
    if i=='+':j+=1
    i=chr(ord(i)+j)
    if i in 'HQ9':
        ok=True
        break
if ok:print('YES')
else:print('NO')

#----------------------------------------------------
if count_time:
    end_time = time.time()
    print('----------------\nRunning time: {} s'
          .format(end_time - start_time))