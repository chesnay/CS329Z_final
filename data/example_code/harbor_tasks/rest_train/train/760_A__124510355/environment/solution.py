month,weekday=map(int,input().split())
days_30=[11,13,4,6]
days=0
if month==2:
    days=28
else:
    try:
        days_30.index(month)
        days=30
    except:
        days=31
print((days+weekday+5)//7)