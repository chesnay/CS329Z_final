row=[]
for i in range(0,4):
    row.append(input())
signal=0    
for i in range(0,3):
    for j in range(0,3):
        if row[i+1][j]==row[i][j+1] and row[i][j+1]==row[i+1][j+1] :
            print("YES")
            signal=1
            break
    if signal==1:
        break        
if signal==0:
    print("NO")