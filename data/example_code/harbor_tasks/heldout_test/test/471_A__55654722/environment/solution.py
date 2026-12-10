arr=list(map(int,input().split()))
arr.sort(reverse=True)
if arr[2]!=arr[3] or arr[1]!=arr[2] and arr[3]!=arr[4]:
    print("Alien")
elif arr[0]==arr[1] and arr[2]==arr[5]:
    print("Elephant")
else:
    print("Bear")