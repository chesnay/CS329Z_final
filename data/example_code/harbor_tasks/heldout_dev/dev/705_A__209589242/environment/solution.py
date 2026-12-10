def Hulk(n):
    
    case1 = 'I hate it'
    case2 = 'I love it'
    case3 = 'I hate that'
    case4 = 'I love that'
    
    
    if n == 1:
        return case1

    if n %2 == 0:
        return (case3 +' '+case4+ ' ')*int(n/2-1)+ case3 + ' '+ case2
    
    if n ==3 :
        return case3 + ' '+ case4 +' '+case1
    if n%2 != 0:  
        return (case3 +' '+case4+ ' ')*int(n/3)+ case3 + ' '+ case4 +' '+case1
     
n  = int(input())
print(Hulk(n))