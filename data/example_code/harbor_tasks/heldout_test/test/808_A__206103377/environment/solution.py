from time import sleep
n=int(input())
i=str(n+1)
test=False

def lucky(n):
    s=0
    for c in range (len(n)):
        if n[c]!="0":
            s=s+1
    return s==1
k=-1
while not( lucky (i)):
    i=i[:len(i)+k-1]+str(int(i[len(i)+k-1])+1)+"0"+i[len(i)+k+1:]
    k=k-1
print(int(i)-n)