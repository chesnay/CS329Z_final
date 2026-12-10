n = int(input())
string = input()

count = 0
res = ""

for index, item in enumerate(string):
    if item == "B":
        count += 1
        if index == n-1:
            res += str(count) + " "
    elif count != 0:
        res += str(count) + " "
        count = 0
    else:
        pass

print(len(res)//2)
if res != "":
    print(res)