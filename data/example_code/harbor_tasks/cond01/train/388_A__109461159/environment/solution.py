n=int(input())
arr=[int(x) for x in input().split()]
arr.sort(reverse=True)
ans=[]
n1=n
ans=0
while(n1>0):
    last=float('inf')
    for i in range(n):
        if(arr[i]!="*"):
            if(last==float('inf')):
                last=arr[i]
                arr[i]="*"
                n1-=1
            elif(arr[i]<last or (arr[i]==last and last>n-i-arr[i+1:].count("*")-1)):
                n1-=1
                last=arr[i]
                arr[i]="*"
               
    ans+=1
print(ans)