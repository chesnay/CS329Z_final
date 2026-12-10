inp = input().split()
if inp[1] == inp[-1]:
    print('Friendship')
elif inp[1]<inp[-1]:
    print('First')
elif inp[1] > inp[-1]:
    print('Second')