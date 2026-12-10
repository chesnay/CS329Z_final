i = input()
q = input()
n = int(i.split()[0])
t = int(i.split()[1])
 
for i in range(len(q)) :
    if q(i) == "B" and q(i+1) == "G" :
        q(i),q(i+1) = q(i+1),q(i)