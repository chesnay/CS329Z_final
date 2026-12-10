from datetime import date as x
print(abs((x(*map(int,input().split(':')))-x(*map(int,input().split(':')))).days))