S1 = input()
s2 = input()
s3 = input()
S = S1 + s2
if " ".join(sorted(S)) in " ".join(sorted(s3)):
    print("YES")
else:
    print("NO")