check_dgit , check_smal ,chec_big  = False,False ,False 
password =input()  
if len(password) <5 :
     print("Too weak")
else: 
    for i in password : 
        if i.isupper() :
              check_big = True
        if i.islower() :
             check_smal = True 
        if i.isdigit() : 
             check_dgit = True
        else: 
             continue
    if check_dgit and check_smal and check_big : 
        print("Correct") 
    else:
         print("Too weak")