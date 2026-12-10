h=iter(sorted(''.join(input().split())))
print(['NO','YES'][all(i in h for i in sorted(''.join(input().split())))])