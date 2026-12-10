n = int(input())
lst = [1,3]
while len(lst) < n:
    lst.append(lst[-1] + lst[-2] + 2)
print(lst[n-1])