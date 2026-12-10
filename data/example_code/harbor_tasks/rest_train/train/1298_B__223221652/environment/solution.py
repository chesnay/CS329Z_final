n = int(input())
seq = list(map(int, input().split()))
for num in seq:
    while seq.count(num) > 1:
        seq.remove(num)
print(len(seq))
print(*seq)