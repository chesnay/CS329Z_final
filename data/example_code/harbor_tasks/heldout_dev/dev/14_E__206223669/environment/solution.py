import itertools 
node_hump = input()
node = int(node_hump.split(' ')[0])
hump = int(node_hump.split(' ')[1])


set = [0,1]

up_down_list = itertools.product(set, repeat = node-1)

correct =0

for up_down in up_down_list: 
    up_down = list(up_down)
    if up_down[0] ==1 and up_down[-1]==0 or up_down[0] ==0 and up_down[-1]==1:
        hump_num=0      
        for i in range(1,node-1):
            if up_down[i-1]==1 & up_down[i]==0:
                hump_num+=1
        if hump_num==hump:
            correct+=1

print(correct)