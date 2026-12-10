gmail = input()
n = len(gmail)

rewrite = gmail[0] # start with the first character

i = 1
at = False
if n >= 5:
    while i <= n - 4:
        if gmail[i:i+2] != 'at' and gmail[i:i+3] != 'dot':
            
            rewrite += gmail[i]
            i += 1
    
        else:
            if at == False and gmail[i:i+2] == "at": 
                
                rewrite += "@"
                i += 2
                at = True
    
            if at == True and gmail[i:i+2] == "at": 
                rewrite += gmail[i]
                i += 1
    
            if gmail[i:i+3] == "dot":
                rewrite += "."
                i += 3
    
    rewrite += gmail[i:]
    print(rewrite)
else:
    rewrite = rewrite + "@" + gmail[-1]
    print(rewrite)