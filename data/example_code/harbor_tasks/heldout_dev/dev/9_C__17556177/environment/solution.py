a = input()
b = ""
for index in range(len(a)):
    if int(a[index]) > 0 or int(a[0]) > 1:
        b += str(1)
    else:
        b += str(0)
print(int(b,2))