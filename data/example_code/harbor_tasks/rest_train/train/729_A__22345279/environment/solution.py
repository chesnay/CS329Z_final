n = int(input())
text = input()
for i in range(n - 2):
    if text[i:i + 3] != "ogo":
        continue
    f = True
    j = i + 3
    for j in range(i + 3, n - 1, 2):
        if text[j:j + 2] != "go":
            f = False
            break
    if f:
        text = text[:i] + "***" + text[j + 2:]
    else:
        text = text[:i] + "***" + text[j:]
print(text)