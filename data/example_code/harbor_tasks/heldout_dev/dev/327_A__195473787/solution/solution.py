e=int(input())
*l,=map(int,input().split())
print(max(sum(l)+j-i-2*sum(l[i:j])for i in range(e)for j in range(i+1,e+1)))