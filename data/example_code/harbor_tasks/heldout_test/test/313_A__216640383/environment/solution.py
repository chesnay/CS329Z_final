n=(input()) 
if "-" not in n :
    print("".join(n))
else:
    
    if len(n)==2:
        print(0)
    else:
        n=list(n[::-1]) ; n.remove(max(n[:2]))
        
        if len(n)==2:
            n.remove("-")
        print("".join(n[::-1]))