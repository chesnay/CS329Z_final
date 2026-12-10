f=lambda:map(int,input().split())
n,c=f()
sr=sl=0
s=list(f())
t=list(f())
for i in range(n):
    sl+=max(0,s[i]-c*sum(t[:i+1]))
    sr+=max(0,s[-1-i]-c*sum(t[-1:-2-i:-1]))
print('Limak' if sl>sr else ['Tie','Radewoosh'][sl<sr])