def generate_lucky(n):
    lucky = str()
 
    for i in range(len(n)):
        if int(n[i]) == 4: lucky += '4'
        elif int(n[i]) < 4: lucky += '4'; lucky += '4' * abs(len(lucky) - len(n)); break
        elif int(n[i]) == 7: lucky += '7'
        elif int(n[i]) < 7: lucky += '7'; lucky += '4' * abs(len(n) - len(lucky)); break
        elif int(n[i]) > 7 and i == 0: lucky = '4'*(len(n) + 1); break
        elif int(n[i]) > 7: lucky = lucky[0:-1] + "74"; lucky += '4' * abs(len(n) - len(lucky)); break
 
    return lucky
 
def generate_super_lucky(lucky):
    for i in range(len(lucky) - 1,-1,-1):
        if lucky.count('7') == lucky.count('4'):
            break
        lucky = lucky[0:i] + '7' + lucky[i + 1:]
    
    return lucky

def only_4_7(n):

    if '0' in n or '1' in n or '2' in n or '3' in n or '5' in n or'6' in n or '8' in n or '9' in n: return False
    return True

n = input()

if n.count('7') == len(n) or len(n) % 2 != 0: 
    if len(n) % 2 != 0:
        n += '#'
    else: n += '##'
    super_lucky = ("4"*(len(n)//2)) + "7"*(len(n)//2) 

elif only_4_7(n) and n.count('4') < n.count('7'):
        lucky = n[:n.rfind('4')] + '7' 
        lucky += '4' * (len(n) - len(lucky))
        super_lucky = generate_super_lucky(lucky)
else:
 
    lucky = generate_lucky(n)

    if len(lucky) % 2 != 0: lucky += '4'

    super_lucky = generate_super_lucky(lucky)
 
print(super_lucky)