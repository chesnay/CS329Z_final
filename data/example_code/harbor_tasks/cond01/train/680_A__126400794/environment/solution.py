values = list(map(int,input().split()))
values.sort(reverse=True)
ans = sum(values)
mini = 0

for i in range(len(values)-2):
    if values[i] == values[i+2]:
        mini = max(mini,3*values[i])
    if values[i] == values[i+1]:
        mini = max(mini, 2*values[i])
    
print(ans - mini)