# to get min num divisable by n and > l --> ceil(l/i)*i
# to get min num divisable by n and > l --> ceil(l/i)*i
# from queue import PriorityQueue
import math 
# from math import gcd
# from functools import reduce
# def find_gcd(list):
#     x = reduce(gcd, list)
#     return x
# a = []


# for KK in range(int(input())):

#     n = int(input())
#     l = list(map(int,input().split()))
#     if n == 1 :
#         a.append(0)
#     else :
#         dic = {}
#         for i in l :
#             dic[i] = dic.get(i,0)+1 
#         ll = []
#         s = list(set(l))
#         r = len(s)
#         for i in range(r):
#             for j in range(i):
#                 for  k in range(min(dic[s[i]],dic[s[j]])) :
#                     ll.append(s[i]+s[j])
        
        
#         for k , v in dic.items() :
#             lll = [k*2]*(v//2)
#             ll += lll

#         dict2 = {}
#         for i in ll :
#             dict2[i] = dict2.get(i,0)+1

#         a.append(max(dict2.values()))
# for i in a :
#     print(i)
    

# import numpy
# print(numpy.bitwise_xor.reduce([1,1,1,1,1]))
# def valid(i,j):
#     if i in range(3) and j in range(3):
#         return True 
#     else :
#         return False 

# n , m = map(int,input().split())
# l = []
# for i in range(n):
#     l.append(list(map(str,input().split())))
# dic = {}
# for i in range(3):
#     for j in range(3):
#         dic[(i,j)] = False
# def fib(l,i,j): 
    
#     if not valid(i,j) or l[i][j] == "X" or dic[(i,j)] == True :
#         return 
    
#     ll.append(1)
#     dic[(i,j)] = True 
#     fib(l,i+1,j)
#     fib(l,i-1,j)
#     fib(l,i,j+1)
#     fib(l,i,j-1)
    
    
# ll = []
# fib(l,0,0)
# print(len(ll))



# def generatebinary(len, cur=""):
#     if len == 0 :
#         print(cur)
#         return 
#     else :
#         generatebinary(len-1,cur+"0")
#         generatebinary(len-1,cur+"1")
#         generatebinary(len-1,cur+"2")


# generatebinary(3)

# def ks(W,weight,value,size):
#     if W == 0 or size == 0 :
#         return 0
#     if weight[size-1] > W :
#         return ks(W,weight,value,size-1)
#     else :
#         return max(value[size-1]+ks(W-weight[size-1],weight,value,size-1),ks(W,weight,value,size-1))
# weight = []
# value = []

# n,m = map(int,input().split())
# for i in range(n):
#     a , b = map(int,input().split())
#     weight.append(a)
#     value.append(b)


# print(ks(m,weight,value,n))




# def find(i,l,lenn,a):
#     if lenn == len(l):
#         a.append(i)
#     else :
#         find(i+l[lenn],l,lenn+1,a)
#         find(i-l[lenn],l,lenn+1,a)

# a = []
# n , m = map(int,input().split())
# l = list(map(int,input().split()))
# find(l[0],l,1,a)
# if m in a:
#     print("YES")
# else :
#     print("NO")
              


# def rev(l,i,a):
#     if i == len(l) :
#         return 
#     else :
#         rev(l,i+1,a)
#         a.append(l[i])

# a = []
# n = int(input())
# l = list(map(int,input().split()))
# rev(l,0,a)
# if a == l :
#     print("YES")
# else :
#     print("NO")

# ll = []
# def find(i,l,MAX):
#     if i == 0 :
#         MAX = l[0]
#     if i == len(l):
#         return 
#     else :
#         if l[i] > MAX:
#             MAX = l[i]
#         print(MAX,end = " ")
#         return find(i+1,l,MAX)


# n = int(input())
# l = list(map(int,input().split()))
# find(0,l,0)

def func(i,n,s,l):
    if n == 0 :
        return 
    if s == 0 :
        l.append("0")
    else:
        if s-i <=(n-1)*9:
            l.append(str(i))
            func(0,n-1,s-i,l)
        else :
            func(i+1,n,s,l)

def func2(i,n,s,l):
    if n == 0 :
        return 
    if s == 0 :
        l.append("0")
        func2(9,n-1,s,l)
    else :
        if s-i >= 0 :
            l.append(str(i))
            func2(9,n-1,s-i,l)
        else :
            func2(i-1,n,s,l)

l1 = []
l2 = []
x , y = map(int,input().split())
if y == 0 and x > 1 :
    print("-1" + " " + "-1")
elif int("9"*x) < y :
    print("-1" + " " + "-1")
else :
    func(1,x,y,l1)
    func2(9,x,y,l2)
    print("".join(l1),end = " ")
    print("".join(l2))