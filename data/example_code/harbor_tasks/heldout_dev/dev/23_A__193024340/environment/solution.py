st = input()
li = []
for i in range(len(st)-1):
  for j in range(1,len(st)):
    new_st = st[i:j]
    if(st.find(new_st,i+1)!=-1):
      li.append(len(new_st))
li.sort()
if(len(li)==0):
  print('Empty')
else:
  print(li[len(li)-1])