arg = [int(i) for i in input().split()]

if arg[1] < arg[2] or arg[3] < arg[0]:
    print(0)
elif arg[0] < arg[2] and arg[1] < arg[3]:
    print(arg[1] - arg[2] - (arg[4] <= arg[1] and arg[4] >= arg[2]) + 1)
elif arg[0] < arg[2] and arg[1] > arg[3]:
    print(arg[3] - arg[2] - (arg[4] <= arg[3] and arg[4] >= arg[2]) + 1)
elif arg[0] > arg[2] and arg[1] < arg[3]:
    print(arg[1] - arg[0] - (arg[4] <= arg[1] and arg[4] >= arg[0]) + 1)
else:
    print(arg[3] - arg[0] - (arg[4] <= arg[3] and arg[4] >= arg[0]) + 1)