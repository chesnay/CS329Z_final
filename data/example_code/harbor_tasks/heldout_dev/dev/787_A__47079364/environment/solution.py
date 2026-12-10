a,b=map(int,input().split())
c,d=map(int,input().split())

# b + ai = d + cj
# b-d + ai = cj

def gcd(a,b):
    if(b==0):
        return a
    else:
        return gcd(b,a%b)

def scream(a,b,c,d):
    for i in range(0,1000000):
        if (b-d) % gcd(a,c) !=0:
            return -1
        elif a==1 and b==1:
            return max(c,d)
        else:
            if (b-d + a*i) % c ==0: # -99 + i % 1 = 0 at i = 1  # 1 + 1i = 100+1j
                return b + a*i

# 1 5 , 3 4   5 + i = 4 + 3j


print(scream(a,b,c,d))