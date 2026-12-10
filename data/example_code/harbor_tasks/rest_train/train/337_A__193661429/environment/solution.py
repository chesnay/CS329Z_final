a=[]
q=[]
n,m = map(int,input().split())
z = input().split()
for i in range(len(z)):
    z[i] = int(z[i])
    
z.sort()
z.reverse()
for j in range(m):
    for k in range(j+1, m):
        p =  z[j] - z[k]
        
        #q.append(m[k])
        #q.append(m[j])
        for t in range(m):
            if z[t] >= z[k] and z[t] <=z[j]:
                q.append(z[t])
            #else:
                #break
        #print(q)        
        if len(q) == n:
            a.append(p)
            q.clear()
        else:
            q.clear()
#print(a)            
           
a.sort()
print(a[0])