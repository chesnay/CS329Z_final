a,b,cd=map(int,input().split())
if cd==0: print("YES" if a==b else "NO")
elif a>0 and b<0 and cd>0: print("NO")
elif a<0 and b>0 and cd<0: print("NO")
else:
    print("YES" if (b-a)%cd==0 else "NO")