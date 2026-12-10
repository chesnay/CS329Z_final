def can_spend(n):
    a = 1234567
    b = 123456
    c = 1234

    values = set()
    values.add(a)
    values.add(b)
    values.add(c)
    values.add(0)

    init = n // a

    ## a + c / a + b
    while(init >= 0):
        current = n - (init * a)
        if current % a in values or current % b in values or current % c in values:
            return  'YES'

        init_b = current // b        
        ## a + b + c
        while(init_b >= 0):
            if current + (init_b * b) + c > n:
                init_b -= 1
                continue
            
            current_b = current - (init_b * b)
            if current_b % b in values or current_b % c in values:
                return  'YES'
            
            init_b -= 1

        init -= 1

    init = n // b

    while(init >= 0):
        current = n - (init * b)
        if  current % b in values or current % c in values:
            return  'YES'
        init -= 1
    
    return 'NO'



n = int(input())
print(can_spend(n))