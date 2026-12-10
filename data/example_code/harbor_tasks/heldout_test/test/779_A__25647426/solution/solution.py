input()

A,B = input(),input()

D = [abs(A.count(x)- B.count(x)) for x in '12345']
print(-1 if any(d % 2 for d in D) else sum(D) //4)