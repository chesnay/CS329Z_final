"""
solving D. Washer, Dryer, Folder
 input: k, n1, n2, n3, t1, t2, t3
 output: smallest number of mins
"""
try:
    k, n1, n2, n3, t1, t2, t3 = map(int, input().split())
except Exception as e:
    print("Invalid input:" + e)
    exit()

k2 = 0
k3 = 0
time_elapsed = 0        # per minute
while k > 0 or k2 >0 or k3 >0:
    time_elapsed += 1
    if (time_elapsed % t3 == 0) and (k3 > 0):      # reached t3
        k3 -= min(k3, n3)
    if (time_elapsed % t2 == 0) and (k2 > 0):      # reached t2
        k3 += min(k2, n2)
        k2 -= min(k2, n2)
    if (time_elapsed % t1 == 0) and (k > 0):      # reached t1
        k2 += min(k, n1)
        k -= min(k, n1)
    #print(str(k) + "\t" + str(k2) + "\t" + str(k3) + "\t\t" + str(time_elapsed))
print(time_elapsed)