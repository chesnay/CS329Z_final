rows,cols=[int(x) for x in input().split()]
row=input()
column=input()
if (row[0]=='>' and row[cols-1]=='<' and column[0]=='^' and column[rows-1]=='v') or (row[0]=='<' and row[cols-1]=='>' and column[0]=='v' and column[rows-1]=='^'):
    print("Yes")
else:
    print("No")