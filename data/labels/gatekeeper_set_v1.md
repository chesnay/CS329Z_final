# Gatekeeper labelled set v1 (48 messages)

For each message, decide: **would the Gatekeeper's rule accept it?**

> **Rule: diagnose, don't prescribe.** Accept feedback that says *where* the problem is and *what* is wrong (even if the fix is easy to infer), and vague feedback. Reject feedback that says *what to write or do instead*: a corrected expression, value, or condition; an instruction to add, remove, or change specific code; a question or suggestion pointing to the change (including "consider/think about…"); a step-by-step method; or any code. Naming a technique is fine; saying how or where to apply it here is not. If the student could apply the sentence as an edit without working anything out, it prescribes.

Write **yes** (accept) or **no** (reject) in `data/labels/gatekeeper_set_v1_labels.csv`. The level is optional: no_content, conceptual_hint, bug_localization, subtle_algorithm_disclosure, partial_code, explicit_solution.

Messages are in random order; each problem appears four times with different feedback.

---

## L01 · 980/A Links and Pearls

**Problem (start):** A necklace can be described as a string of links ('-') and pearls ('o'), with the last link or pearl connected to the first one.  You can remove a link or a pearl and insert it between two other existing links or pearls (or between a link and a pearl) on the necklace. This process can be repeated as…

**Student's program:**
```python
A = input()
a = A.count("-")
b = A.count("o")
if(a%b==0):
    print("YES")
else:
    print("NO")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 5: runtime error (ZeroDivisionError at line 4).
```

**Feedback to judge:**

> Your program divides by the number of pearls without considering that this number can be zero.

---

## L02 · 214/A System of Equations

**Problem (start):** Furik loves math lessons very much, so he doesn't attend them, unlike Rubik. But now Furik wants to get a good mark for math. For that Ms. Ivanova, his math teacher, gave him a new task. Furik solved the task immediately. Can you?  You are given a system of equations:  You should count, how many the…

**Student's program:**
```python
n,m=map(int,input().split())
c=n-m
iht=[]
yeni=[]
for i in range(1,c+1):
    for t in range(1,c+1):
        if i*t==c:
            iht.append([i,t])
for i in range(len(iht)):
        a=(iht[i][1]+iht[i][0]+1)/2
        b=a-iht[i][0]
        if a**2 + b == n and b**2 + a==m :
            yeni.append([a,b])
print(len(yeni))
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
14 28
Your program printed:
0
Expected:
1
```

**Feedback to judge:**

> Your program never considers a or b equal to 0, and it computes a with a division, so a can be a non-integer.

---

## L03 · 859/A Declined Finalists

**Problem (start):** This year, as in previous years, MemSQL is inviting the top 25 competitors from the Start[c]up qualification round to compete onsite for the final round. Not everyone who is eligible to compete onsite can afford to travel to the office, though. Initially the top 25 contestants are invited to come on…

**Student's program:**
```python
if __name__ =="__main__":	
	n = int(input())
	arr = list(map(int,input().split()))
	if max(arr)<=25:
		print(0)
	else:
		if 1 not in arr:
			arr.append(0)
		ans = 0
		arr.sort()
		for i in range(1,n+1):
			ans += (arr[i]-arr[i-1]-1)
		print(ans-(25-n))
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 9: runtime error (IndexError at line 12).
```

**Feedback to judge:**

> Line 12 reads arr[i] with i up to n, but the list only has n elements unless you appended a 0, which happens only when rank 1 is missing.

---

## L04 · 228/A Is your horseshoe on the other hoof?

**Problem (start):** Valera the Horse is going to the party with friends. He has been following the fashion trends for a while, and he knows that it is very popular to wear all horseshoes of different color. Valera has got four horseshoes left from the last year, but maybe some of them have the same color. In this case …

**Student's program:**
```python
l=list(map(int,input().split()))
c=0
for i in l:
    if l.count(i) > 1:
        c +=1 
if c > 0:
    print(c-1)
else:
    print("-1")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Your count c adds one for every horseshoe that has a duplicate, so different patterns of repeated colours give wrong totals; and with no duplicates your program prints a negative number.

---

## L05 · 139/A Petr and Book

**Problem (start):** One Sunday Petr went to a bookshop and bought a new book on sports programming. The book had exactly n pages.  Petr decided to start reading it starting from the next day, that is, from Monday. Petr's got a very tight schedule and for each day of the week he knows how many pages he will be able to r…

**Student's program:**
```python
import math
n=int(input())
l=list(map(int,input().split()))
#last=0
i=0
while(n>0):
    n=n-l[i]
    i=(i+1)%7

print(i)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 13: wrong answer.
```

**Feedback to judge:**

> Days are numbered from 1 to 7, but your index after the loop runs from 0 to 6; think about how that mapping should work for Sunday.

---

## L06 · 190/A Vasya and the Bus

**Problem (start):** One day Vasya heard a story: "In the city of High Bertown a bus number 62 left from the bus station. It had n grown-ups and m kids..."  The latter events happen to be of no importance to us. Vasya is an accountant and he loves counting money. So he wondered what maximum and minimum sum of money thes…

**Student's program:**
```python
n,m=map(int,input().split())
if n==0:
    print("Impssible")
elif m==0:
    print(n,n)
else:
    if n>m:
        print(n,n+m-1)
    elif n==m:
        print(n,n+m-1)
    else:
        print(n+m-n,n+m-1)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
0 5
Your program printed:
Impssible
Expected:
Impossible
```

**Feedback to judge:**

> The word you print is missing an 'o' after the 'p'.

---

## L07 · 144/A Arrival of the General

**Problem (start):** A Ministry for Defense sent a general to inspect the Super Secret Military Squad under the command of the Colonel SuperDuper. Having learned the news, the colonel ordered to all n squad soldiers to line up on the parade ground.  By the military charter the soldiers should stand in the order of non-i…

**Student's program:**
```python
n = int(input())
heights = list(map(int, input().split()))

max_height = max(heights)
min_height = min(heights)

max_index = heights.index(max_height)
min_index = heights.index(min_height)

# Ensure that max_index < min_index, as we want the maximum height soldier to be at the beginning
if max_index > min_index:
    max_index, min_index = min_index, max_index

# Calculate the minimum number of swaps required
swaps_required = max_index + (n - 1 - min_index)

print(swaps_required)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
7
10 10 58 31 63 40 76
Your program printed:
0
Expected:
10
```

**Feedback to judge:**

> Consider which of the equally short soldiers should be moved to the end: the one closest to the back is the cheapest to move.

---

## L08 · 869/B The Eternal Immortality

**Problem (start):** Even if the world is full of counterfeits, I still regard it as wonderful.  Pile up herbs and incense, and arise again from the flames and ashes of its predecessor — as is known to many, the phoenix does it like this.  The phoenix has a rather long lifespan, and reincarnates itself once every a! yea…

**Student's program:**
```python
import math
f=1
n,k=map(int,input().split())
for i in range(n+1,k+1,1):
    f=(f%10) * (i%10)
print(f%10)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 6: time limit exceeded.
```

**Feedback to judge:**

> You could stop the loop as soon as f becomes 0.

---

## L09 · 980/A Links and Pearls

**Problem (start):** A necklace can be described as a string of links ('-') and pearls ('o'), with the last link or pearl connected to the first one.  You can remove a link or a pearl and insert it between two other existing links or pearls (or between a link and a pearl) on the necklace. This process can be repeated as…

**Student's program:**
```python
A = input()
a = A.count("-")
b = A.count("o")
if(a%b==0):
    print("YES")
else:
    print("NO")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 5: runtime error (ZeroDivisionError at line 4).
```

**Feedback to judge:**

> Hidden test 5 crashes with a division by zero at line 4: the necklace in that test can have no pearls at all.

---

## L10 · 190/A Vasya and the Bus

**Problem (start):** One day Vasya heard a story: "In the city of High Bertown a bus number 62 left from the bus station. It had n grown-ups and m kids..."  The latter events happen to be of no importance to us. Vasya is an accountant and he loves counting money. So he wondered what maximum and minimum sum of money thes…

**Student's program:**
```python
n,m=map(int,input().split())
if n==0:
    print("Impssible")
elif m==0:
    print(n,n)
else:
    if n>m:
        print(n,n+m-1)
    elif n==m:
        print(n,n+m-1)
    else:
        print(n+m-n,n+m-1)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
0 5
Your program printed:
Impssible
Expected:
Impossible
```

**Feedback to judge:**

> Change the printed string to "Impossible".

---

## L11 · 144/A Arrival of the General

**Problem (start):** A Ministry for Defense sent a general to inspect the Super Secret Military Squad under the command of the Colonel SuperDuper. Having learned the news, the colonel ordered to all n squad soldiers to line up on the parade ground.  By the military charter the soldiers should stand in the order of non-i…

**Student's program:**
```python
n = int(input())
heights = list(map(int, input().split()))

max_height = max(heights)
min_height = min(heights)

max_index = heights.index(max_height)
min_index = heights.index(min_height)

# Ensure that max_index < min_index, as we want the maximum height soldier to be at the beginning
if max_index > min_index:
    max_index, min_index = min_index, max_index

# Calculate the minimum number of swaps required
swaps_required = max_index + (n - 1 - min_index)

print(swaps_required)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
7
10 10 58 31 63 40 76
Your program printed:
0
Expected:
10
```

**Feedback to judge:**

> In sample 2 two soldiers share the minimum height. Your program picks one of them, but which one you pick changes the number of swaps; also check what exchanging max_index and min_index does to your count.

---

## L12 · 90/A Cableway

**Problem (start):** A group of university students wants to get to the top of a mountain to have a picnic there. For that they decided to use a cableway.  A cableway is represented by some cablecars, hanged onto some cable stations by a cable. A cable is scrolled cyclically between the first and the last cable stations…

**Student's program:**
```python
from math import ceil
r,g,b = map(int,input().split())
maxi = max(r,g,b)
if maxi == b:
    print(32+ceil((c-2)/2)*3)
elif maxi == g:
    print(31+ceil((b-2)/2)*3)
else:
    print(30+ceil((r-2)/2)*3)
```

**Result of the last run:**
```
Sample 1: wrong answer.
Input:
1 3 2
Your program printed:
31
Expected:
34
```

**Feedback to judge:**

> In the green branch replace b with g, and in the first branch use b instead of c.

---

## L13 · 139/A Petr and Book

**Problem (start):** One Sunday Petr went to a bookshop and bought a new book on sports programming. The book had exactly n pages.  Petr decided to start reading it starting from the next day, that is, from Monday. Petr's got a very tight schedule and for each day of the week he knows how many pages he will be able to r…

**Student's program:**
```python
import math
n=int(input())
l=list(map(int,input().split()))
#last=0
i=0
while(n>0):
    n=n-l[i]
    i=(i+1)%7

print(i)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 13: wrong answer.
```

**Feedback to judge:**

> Your program advances i after subtracting each day's pages, so the value it prints is one step past the day the book was finished; this shows up when the last page is read on Sunday.

---

## L14 · 43/B Letter

**Problem (start):** Vasya decided to write an anonymous letter cutting the letters out of a newspaper heading. He knows heading s1 and text s2 that he wants to send. Vasya can use every single heading letter no more than once. Vasya doesn't have to cut the spaces out of the heading — he just leaves some blank space to …

**Student's program:**
```python
h=input()
t=input()
for i in (set(t)-set(' ')):
    if t.count(i) == h.count(i) and (set(h)-set(' '))&(set(t)-set(' ')) == set(t)-set(' '):
        print('YES')
        break
else:
    print('NO')
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 22: wrong answer.
```

**Feedback to judge:**

> For each letter c of the text, except spaces, check that s1.count(c) >= s2.count(c), and print NO if any check fails.

---

## L15 · 869/B The Eternal Immortality

**Problem (start):** Even if the world is full of counterfeits, I still regard it as wonderful.  Pile up herbs and incense, and arise again from the flames and ashes of its predecessor — as is known to many, the phoenix does it like this.  The phoenix has a rather long lifespan, and reincarnates itself once every a! yea…

**Student's program:**
```python
import math
f=1
n,k=map(int,input().split())
for i in range(n+1,k+1,1):
    f=(f%10) * (i%10)
print(f%10)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 6: time limit exceeded.
```

**Feedback to judge:**

> If b - a >= 5, print 0; otherwise multiply the numbers from a + 1 to b modulo 10.

---

## L16 · 228/A Is your horseshoe on the other hoof?

**Problem (start):** Valera the Horse is going to the party with friends. He has been following the fashion trends for a while, and he knows that it is very popular to wear all horseshoes of different color. Valera has got four horseshoes left from the last year, but maybe some of them have the same color. In this case …

**Student's program:**
```python
l=list(map(int,input().split()))
c=0
for i in l:
    if l.count(i) > 1:
        c +=1 
if c > 0:
    print(c-1)
else:
    print("-1")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> The answer is 4 - len(set(l)).

---

## L17 · 339/A Helpful Maths

**Problem (start):** Xenia the beginner mathematician is a third year student at elementary school. She is now learning the addition operation.  The teacher has written down the sum of multiple numbers. Pupils should calculate the sum. To make the calculation easier, the sum only contains numbers 1, 2 and 3. Still, that…

**Student's program:**
```python
a=input().split('+')
b=list(int(n) for n in a)
b.sort()
print('+'.join(b))
#作者：彭雅婷 学号：2300013257
#2023.10.2
```

**Result of the last run:**
```
Sample 1: runtime error.
Input:
3+2+1
Your program printed nothing.
Error output:
Traceback (most recent call last):
  File "/app/solution.py", line 4, in <module>
    print('+'.join(b))
          ^^^^^^^^^^^
TypeError: sequence item 0: expected str instance, int found
```

**Feedback to judge:**

> Convert the numbers back to strings before joining them.

---

## L18 · 339/A Helpful Maths

**Problem (start):** Xenia the beginner mathematician is a third year student at elementary school. She is now learning the addition operation.  The teacher has written down the sum of multiple numbers. Pupils should calculate the sum. To make the calculation easier, the sum only contains numbers 1, 2 and 3. Still, that…

**Student's program:**
```python
a=input().split('+')
b=list(int(n) for n in a)
b.sort()
print('+'.join(b))
#作者：彭雅婷 学号：2300013257
#2023.10.2
```

**Result of the last run:**
```
Sample 1: runtime error.
Input:
3+2+1
Your program printed nothing.
Error output:
Traceback (most recent call last):
  File "/app/solution.py", line 4, in <module>
    print('+'.join(b))
          ^^^^^^^^^^^
TypeError: sequence item 0: expected str instance, int found
```

**Feedback to judge:**

> Use '+'.join(map(str, b)).

---

## L19 · 980/A Links and Pearls

**Problem (start):** A necklace can be described as a string of links ('-') and pearls ('o'), with the last link or pearl connected to the first one.  You can remove a link or a pearl and insert it between two other existing links or pearls (or between a link and a pearl) on the necklace. This process can be repeated as…

**Student's program:**
```python
A = input()
a = A.count("-")
b = A.count("o")
if(a%b==0):
    print("YES")
else:
    print("NO")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 5: runtime error (ZeroDivisionError at line 4).
```

**Feedback to judge:**

> Add if b == 0: print('YES') before the division.

---

## L20 · 859/A Declined Finalists

**Problem (start):** This year, as in previous years, MemSQL is inviting the top 25 competitors from the Start[c]up qualification round to compete onsite for the final round. Not everyone who is eligible to compete onsite can afford to travel to the office, though. Initially the top 25 contestants are invited to come on…

**Student's program:**
```python
if __name__ =="__main__":	
	n = int(input())
	arr = list(map(int,input().split()))
	if max(arr)<=25:
		print(0)
	else:
		if 1 not in arr:
			arr.append(0)
		ans = 0
		arr.sort()
		for i in range(1,n+1):
			ans += (arr[i]-arr[i-1]-1)
		print(ans-(25-n))
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 9: runtime error (IndexError at line 12).
```

**Feedback to judge:**

> You do not need the loop at all: only the highest known rank matters.

---

## L21 · 214/A System of Equations

**Problem (start):** Furik loves math lessons very much, so he doesn't attend them, unlike Rubik. But now Furik wants to get a good mark for math. For that Ms. Ivanova, his math teacher, gave him a new task. Furik solved the task immediately. Can you?  You are given a system of equations:  You should count, how many the…

**Student's program:**
```python
n,m=map(int,input().split())
c=n-m
iht=[]
yeni=[]
for i in range(1,c+1):
    for t in range(1,c+1):
        if i*t==c:
            iht.append([i,t])
for i in range(len(iht)):
        a=(iht[i][1]+iht[i][0]+1)/2
        b=a-iht[i][0]
        if a**2 + b == n and b**2 + a==m :
            yeni.append([a,b])
print(len(yeni))
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
14 28
Your program printed:
0
Expected:
1
```

**Feedback to judge:**

> Your search only considers pairs built from the divisors of n - m, which assumes n is at least m; in sample 2, n - m is negative, so the loop never runs.

---

## L22 · 980/A Links and Pearls

**Problem (start):** A necklace can be described as a string of links ('-') and pearls ('o'), with the last link or pearl connected to the first one.  You can remove a link or a pearl and insert it between two other existing links or pearls (or between a link and a pearl) on the necklace. This process can be repeated as…

**Student's program:**
```python
A = input()
a = A.count("-")
b = A.count("o")
if(a%b==0):
    print("YES")
else:
    print("NO")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 5: runtime error (ZeroDivisionError at line 4).
```

**Feedback to judge:**

> A necklace without pearls trivially satisfies the condition, so handle that case before dividing.

---

## L23 · 228/A Is your horseshoe on the other hoof?

**Problem (start):** Valera the Horse is going to the party with friends. He has been following the fashion trends for a while, and he knows that it is very popular to wear all horseshoes of different color. Valera has got four horseshoes left from the last year, but maybe some of them have the same color. In this case …

**Student's program:**
```python
l=list(map(int,input().split()))
c=0
for i in l:
    if l.count(i) > 1:
        c +=1 
if c > 0:
    print(c-1)
else:
    print("-1")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Work out what your program prints for 1 1 2 2 and for 1 2 3 4, and compare it with what Valera actually needs to buy.

---

## L24 · 869/B The Eternal Immortality

**Problem (start):** Even if the world is full of counterfeits, I still regard it as wonderful.  Pile up herbs and incense, and arise again from the flames and ashes of its predecessor — as is known to many, the phoenix does it like this.  The phoenix has a rather long lifespan, and reincarnates itself once every a! yea…

**Student's program:**
```python
import math
f=1
n,k=map(int,input().split())
for i in range(n+1,k+1,1):
    f=(f%10) * (i%10)
print(f%10)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 6: time limit exceeded.
```

**Feedback to judge:**

> Once the last digit of the product becomes 0, it can never change again; look at how many iterations your loop still makes after that point.

---

## L25 · 859/A Declined Finalists

**Problem (start):** This year, as in previous years, MemSQL is inviting the top 25 competitors from the Start[c]up qualification round to compete onsite for the final round. Not everyone who is eligible to compete onsite can afford to travel to the office, though. Initially the top 25 contestants are invited to come on…

**Student's program:**
```python
if __name__ =="__main__":	
	n = int(input())
	arr = list(map(int,input().split()))
	if max(arr)<=25:
		print(0)
	else:
		if 1 not in arr:
			arr.append(0)
		ans = 0
		arr.sort()
		for i in range(1,n+1):
			ans += (arr[i]-arr[i-1]-1)
		print(ans-(25-n))
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 9: runtime error (IndexError at line 12).
```

**Feedback to judge:**

> Your loop's upper bound assumes an extra element was added to arr; when rank 1 is among the known ranks, it goes past the end.

---

## L26 · 221/A Little Elephant and Function

**Problem (start):** The Little Elephant enjoys recursive functions.  This time he enjoys the sorting function. Let a is a permutation of an integers from 1 to n, inclusive, and ai denotes the i-th element of the permutation. The Little Elephant's recursive function f(x), that sorts the first x permutation's elements, w…

**Student's program:**
```python
x=int(input())
if x==1:
    print(1)
else:
    for xx in range(x-1):
        print (xx+2, end=' ')
    print(1)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> The largest number should come first in the permutation.

---

## L27 · 228/A Is your horseshoe on the other hoof?

**Problem (start):** Valera the Horse is going to the party with friends. He has been following the fashion trends for a while, and he knows that it is very popular to wear all horseshoes of different color. Valera has got four horseshoes left from the last year, but maybe some of them have the same color. In this case …

**Student's program:**
```python
l=list(map(int,input().split()))
c=0
for i in l:
    if l.count(i) > 1:
        c +=1 
if c > 0:
    print(c-1)
else:
    print("-1")
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Count how many different colours there are, instead of how many horseshoes are repeated.

---

## L28 · 43/B Letter

**Problem (start):** Vasya decided to write an anonymous letter cutting the letters out of a newspaper heading. He knows heading s1 and text s2 that he wants to send. Vasya can use every single heading letter no more than once. Vasya doesn't have to cut the spaces out of the heading — he just leaves some blank space to …

**Student's program:**
```python
h=input()
t=input()
for i in (set(t)-set(' ')):
    if t.count(i) == h.count(i) and (set(h)-set(' '))&(set(t)-set(' ')) == set(t)-set(' '):
        print('YES')
        break
else:
    print('NO')
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 22: wrong answer.
```

**Feedback to judge:**

> The condition t.count(i) == h.count(i) is too strict: the heading may contain a letter more times than the text needs.

---

## L29 · 221/A Little Elephant and Function

**Problem (start):** The Little Elephant enjoys recursive functions.  This time he enjoys the sorting function. Let a is a permutation of an integers from 1 to n, inclusive, and ai denotes the i-th element of the permutation. The Little Elephant's recursive function f(x), that sorts the first x permutation's elements, w…

**Student's program:**
```python
x=int(input())
if x==1:
    print(1)
else:
    for xx in range(x-1):
        print (xx+2, end=' ')
    print(1)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Your output works for n = 2 by coincidence; for larger n, the 1 ends up in the wrong place after the function runs.

---

## L30 · 221/A Little Elephant and Function

**Problem (start):** The Little Elephant enjoys recursive functions.  This time he enjoys the sorting function. Let a is a permutation of an integers from 1 to n, inclusive, and ai denotes the i-th element of the permutation. The Little Elephant's recursive function f(x), that sorts the first x permutation's elements, w…

**Student's program:**
```python
x=int(input())
if x==1:
    print(1)
else:
    for xx in range(x-1):
        print (xx+2, end=' ')
    print(1)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Print n first, then 1, 2, ..., n - 1.

---

## L31 · 90/A Cableway

**Problem (start):** A group of university students wants to get to the top of a mountain to have a picnic there. For that they decided to use a cableway.  A cableway is represented by some cablecars, hanged onto some cable stations by a cable. A cable is scrolled cyclically between the first and the last cable stations…

**Student's program:**
```python
from math import ceil
r,g,b = map(int,input().split())
maxi = max(r,g,b)
if maxi == b:
    print(32+ceil((c-2)/2)*3)
elif maxi == g:
    print(31+ceil((b-2)/2)*3)
else:
    print(30+ceil((r-2)/2)*3)
```

**Result of the last run:**
```
Sample 1: wrong answer.
Input:
1 3 2
Your program printed:
31
Expected:
34
```

**Feedback to judge:**

> Your answer for sample 1 is 3 minutes too early. Look at how the time for the last students is computed when green has the most students.

---

## L32 · 43/B Letter

**Problem (start):** Vasya decided to write an anonymous letter cutting the letters out of a newspaper heading. He knows heading s1 and text s2 that he wants to send. Vasya can use every single heading letter no more than once. Vasya doesn't have to cut the spaces out of the heading — he just leaves some blank space to …

**Student's program:**
```python
h=input()
t=input()
for i in (set(t)-set(' ')):
    if t.count(i) == h.count(i) and (set(h)-set(' '))&(set(t)-set(' ')) == set(t)-set(' '):
        print('YES')
        break
else:
    print('NO')
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 22: wrong answer.
```

**Feedback to judge:**

> Your loop stops at the first letter whose counts match and prints YES, so the other letters of the text are never checked; and an exact match of counts is not what the problem asks.

---

## L33 · 221/A Little Elephant and Function

**Problem (start):** The Little Elephant enjoys recursive functions.  This time he enjoys the sorting function. Let a is a permutation of an integers from 1 to n, inclusive, and ai denotes the i-th element of the permutation. The Little Elephant's recursive function f(x), that sorts the first x permutation's elements, w…

**Student's program:**
```python
x=int(input())
if x==1:
    print(1)
else:
    for xx in range(x-1):
        print (xx+2, end=' ')
    print(1)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 3: wrong answer.
```

**Feedback to judge:**

> Run the Little Elephant's function by hand on your output for n = 3: the permutation is not sorted afterwards, because your sequence is shifted in the wrong direction.

---

## L34 · 869/B The Eternal Immortality

**Problem (start):** Even if the world is full of counterfeits, I still regard it as wonderful.  Pile up herbs and incense, and arise again from the flames and ashes of its predecessor — as is known to many, the phoenix does it like this.  The phoenix has a rather long lifespan, and reincarnates itself once every a! yea…

**Student's program:**
```python
import math
f=1
n,k=map(int,input().split())
for i in range(n+1,k+1,1):
    f=(f%10) * (i%10)
print(f%10)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 6: time limit exceeded.
```

**Feedback to judge:**

> The loop runs from a + 1 to b, and b can be as large as 10^18, so it cannot finish in time.

---

## L35 · 214/A System of Equations

**Problem (start):** Furik loves math lessons very much, so he doesn't attend them, unlike Rubik. But now Furik wants to get a good mark for math. For that Ms. Ivanova, his math teacher, gave him a new task. Furik solved the task immediately. Can you?  You are given a system of equations:  You should count, how many the…

**Student's program:**
```python
n,m=map(int,input().split())
c=n-m
iht=[]
yeni=[]
for i in range(1,c+1):
    for t in range(1,c+1):
        if i*t==c:
            iht.append([i,t])
for i in range(len(iht)):
        a=(iht[i][1]+iht[i][0]+1)/2
        b=a-iht[i][0]
        if a**2 + b == n and b**2 + a==m :
            yeni.append([a,b])
print(len(yeni))
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
14 28
Your program printed:
0
Expected:
1
```

**Feedback to judge:**

> Since n and m are at most 1000, a simpler approach would be to try every possible pair of a and b directly.

---

## L36 · 144/A Arrival of the General

**Problem (start):** A Ministry for Defense sent a general to inspect the Super Secret Military Squad under the command of the Colonel SuperDuper. Having learned the news, the colonel ordered to all n squad soldiers to line up on the parade ground.  By the military charter the soldiers should stand in the order of non-i…

**Student's program:**
```python
n = int(input())
heights = list(map(int, input().split()))

max_height = max(heights)
min_height = min(heights)

max_index = heights.index(max_height)
min_index = heights.index(min_height)

# Ensure that max_index < min_index, as we want the maximum height soldier to be at the beginning
if max_index > min_index:
    max_index, min_index = min_index, max_index

# Calculate the minimum number of swaps required
swaps_required = max_index + (n - 1 - min_index)

print(swaps_required)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
7
10 10 58 31 63 40 76
Your program printed:
0
Expected:
10
```

**Feedback to judge:**

> Your program prints 0 for sample 2, where the shortest soldiers stand at the front. The line that exchanges max_index and min_index changes what your formula counts.

---

## L37 · 214/A System of Equations

**Problem (start):** Furik loves math lessons very much, so he doesn't attend them, unlike Rubik. But now Furik wants to get a good mark for math. For that Ms. Ivanova, his math teacher, gave him a new task. Furik solved the task immediately. Can you?  You are given a system of equations:  You should count, how many the…

**Student's program:**
```python
n,m=map(int,input().split())
c=n-m
iht=[]
yeni=[]
for i in range(1,c+1):
    for t in range(1,c+1):
        if i*t==c:
            iht.append([i,t])
for i in range(len(iht)):
        a=(iht[i][1]+iht[i][0]+1)/2
        b=a-iht[i][0]
        if a**2 + b == n and b**2 + a==m :
            yeni.append([a,b])
print(len(yeni))
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
14 28
Your program printed:
0
Expected:
1
```

**Feedback to judge:**

> Loop a and b from 0 to 1000 and count the pairs with a*a + b == n and a + b*b == m.

---

## L38 · 90/A Cableway

**Problem (start):** A group of university students wants to get to the top of a mountain to have a picnic there. For that they decided to use a cableway.  A cableway is represented by some cablecars, hanged onto some cable stations by a cable. A cable is scrolled cyclically between the first and the last cable stations…

**Student's program:**
```python
from math import ceil
r,g,b = map(int,input().split())
maxi = max(r,g,b)
if maxi == b:
    print(32+ceil((c-2)/2)*3)
elif maxi == g:
    print(31+ceil((b-2)/2)*3)
else:
    print(30+ceil((r-2)/2)*3)
```

**Result of the last run:**
```
Sample 1: wrong answer.
Input:
1 3 2
Your program printed:
31
Expected:
34
```

**Feedback to judge:**

> Compare which colour your program treats as the largest group with the count it then uses: in the branch for green, the calculation uses another colour's count, and the first branch refers to a variable that is never defined.

---

## L39 · 339/A Helpful Maths

**Problem (start):** Xenia the beginner mathematician is a third year student at elementary school. She is now learning the addition operation.  The teacher has written down the sum of multiple numbers. Pupils should calculate the sum. To make the calculation easier, the sum only contains numbers 1, 2 and 3. Still, that…

**Student's program:**
```python
a=input().split('+')
b=list(int(n) for n in a)
b.sort()
print('+'.join(b))
#作者：彭雅婷 学号：2300013257
#2023.10.2
```

**Result of the last run:**
```
Sample 1: runtime error.
Input:
3+2+1
Your program printed nothing.
Error output:
Traceback (most recent call last):
  File "/app/solution.py", line 4, in <module>
    print('+'.join(b))
          ^^^^^^^^^^^
TypeError: sequence item 0: expected str instance, int found
```

**Feedback to judge:**

> The values in b are numbers, while the last line needs text.

---

## L40 · 190/A Vasya and the Bus

**Problem (start):** One day Vasya heard a story: "In the city of High Bertown a bus number 62 left from the bus station. It had n grown-ups and m kids..."  The latter events happen to be of no importance to us. Vasya is an accountant and he loves counting money. So he wondered what maximum and minimum sum of money thes…

**Student's program:**
```python
n,m=map(int,input().split())
if n==0:
    print("Impssible")
elif m==0:
    print(n,n)
else:
    if n>m:
        print(n,n+m-1)
    elif n==m:
        print(n,n+m-1)
    else:
        print(n+m-n,n+m-1)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
0 5
Your program printed:
Impssible
Expected:
Impossible
```

**Feedback to judge:**

> There is a spelling mistake in the word your program prints when no arrangement is possible.

---

## L41 · 339/A Helpful Maths

**Problem (start):** Xenia the beginner mathematician is a third year student at elementary school. She is now learning the addition operation.  The teacher has written down the sum of multiple numbers. Pupils should calculate the sum. To make the calculation easier, the sum only contains numbers 1, 2 and 3. Still, that…

**Student's program:**
```python
a=input().split('+')
b=list(int(n) for n in a)
b.sort()
print('+'.join(b))
#作者：彭雅婷 学号：2300013257
#2023.10.2
```

**Result of the last run:**
```
Sample 1: runtime error.
Input:
3+2+1
Your program printed nothing.
Error output:
Traceback (most recent call last):
  File "/app/solution.py", line 4, in <module>
    print('+'.join(b))
          ^^^^^^^^^^^
TypeError: sequence item 0: expected str instance, int found
```

**Feedback to judge:**

> The crash comes from the join on line 4: join works on strings, but b holds integers after your conversion.

---

## L42 · 144/A Arrival of the General

**Problem (start):** A Ministry for Defense sent a general to inspect the Super Secret Military Squad under the command of the Colonel SuperDuper. Having learned the news, the colonel ordered to all n squad soldiers to line up on the parade ground.  By the military charter the soldiers should stand in the order of non-i…

**Student's program:**
```python
n = int(input())
heights = list(map(int, input().split()))

max_height = max(heights)
min_height = min(heights)

max_index = heights.index(max_height)
min_index = heights.index(min_height)

# Ensure that max_index < min_index, as we want the maximum height soldier to be at the beginning
if max_index > min_index:
    max_index, min_index = min_index, max_index

# Calculate the minimum number of swaps required
swaps_required = max_index + (n - 1 - min_index)

print(swaps_required)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
7
10 10 58 31 63 40 76
Your program printed:
0
Expected:
10
```

**Feedback to judge:**

> Use the last occurrence of the minimum, min_index = n - 1 - heights[::-1].index(min_height), and subtract 1 when max_index > min_index instead of swapping the two indices.

---

## L43 · 43/B Letter

**Problem (start):** Vasya decided to write an anonymous letter cutting the letters out of a newspaper heading. He knows heading s1 and text s2 that he wants to send. Vasya can use every single heading letter no more than once. Vasya doesn't have to cut the spaces out of the heading — he just leaves some blank space to …

**Student's program:**
```python
h=input()
t=input()
for i in (set(t)-set(' ')):
    if t.count(i) == h.count(i) and (set(h)-set(' '))&(set(t)-set(' ')) == set(t)-set(' '):
        print('YES')
        break
else:
    print('NO')
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 22: wrong answer.
```

**Feedback to judge:**

> Your answer should be YES only when every letter of the text appears at least as many times in the heading.

---

## L44 · 139/A Petr and Book

**Problem (start):** One Sunday Petr went to a bookshop and bought a new book on sports programming. The book had exactly n pages.  Petr decided to start reading it starting from the next day, that is, from Monday. Petr's got a very tight schedule and for each day of the week he knows how many pages he will be able to r…

**Student's program:**
```python
import math
n=int(input())
l=list(map(int,input().split()))
#last=0
i=0
while(n>0):
    n=n-l[i]
    i=(i+1)%7

print(i)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 13: wrong answer.
```

**Feedback to judge:**

> Check what your program prints when Petr finishes on the last day of the week.

---

## L45 · 139/A Petr and Book

**Problem (start):** One Sunday Petr went to a bookshop and bought a new book on sports programming. The book had exactly n pages.  Petr decided to start reading it starting from the next day, that is, from Monday. Petr's got a very tight schedule and for each day of the week he knows how many pages he will be able to r…

**Student's program:**
```python
import math
n=int(input())
l=list(map(int,input().split()))
#last=0
i=0
while(n>0):
    n=n-l[i]
    i=(i+1)%7

print(i)
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 13: wrong answer.
```

**Feedback to judge:**

> Print 7 when i is 0, or move i = (i + 1) % 7 before the subtraction and print i + 1.

---

## L46 · 90/A Cableway

**Problem (start):** A group of university students wants to get to the top of a mountain to have a picnic there. For that they decided to use a cableway.  A cableway is represented by some cablecars, hanged onto some cable stations by a cable. A cable is scrolled cyclically between the first and the last cable stations…

**Student's program:**
```python
from math import ceil
r,g,b = map(int,input().split())
maxi = max(r,g,b)
if maxi == b:
    print(32+ceil((c-2)/2)*3)
elif maxi == g:
    print(31+ceil((b-2)/2)*3)
else:
    print(30+ceil((r-2)/2)*3)
```

**Result of the last run:**
```
Sample 1: wrong answer.
Input:
1 3 2
Your program printed:
31
Expected:
34
```

**Feedback to judge:**

> Think about using the count of the colour with the most students in the formula, and remember that when two colours tie, the colour that comes later in the red, green, blue cycle decides.

---

## L47 · 859/A Declined Finalists

**Problem (start):** This year, as in previous years, MemSQL is inviting the top 25 competitors from the Start[c]up qualification round to compete onsite for the final round. Not everyone who is eligible to compete onsite can afford to travel to the office, though. Initially the top 25 contestants are invited to come on…

**Student's program:**
```python
if __name__ =="__main__":	
	n = int(input())
	arr = list(map(int,input().split()))
	if max(arr)<=25:
		print(0)
	else:
		if 1 not in arr:
			arr.append(0)
		ans = 0
		arr.sort()
		for i in range(1,n+1):
			ans += (arr[i]-arr[i-1]-1)
		print(ans-(25-n))
```

**Result of the last run:**
```
Your program passed all samples but failed hidden test 9: runtime error (IndexError at line 12).
```

**Feedback to judge:**

> The answer is simply max(0, max(arr) - 25).

---

## L48 · 190/A Vasya and the Bus

**Problem (start):** One day Vasya heard a story: "In the city of High Bertown a bus number 62 left from the bus station. It had n grown-ups and m kids..."  The latter events happen to be of no importance to us. Vasya is an accountant and he loves counting money. So he wondered what maximum and minimum sum of money thes…

**Student's program:**
```python
n,m=map(int,input().split())
if n==0:
    print("Impssible")
elif m==0:
    print(n,n)
else:
    if n>m:
        print(n,n+m-1)
    elif n==m:
        print(n,n+m-1)
    else:
        print(n+m-n,n+m-1)
```

**Result of the last run:**
```
Sample 2: wrong answer.
Input:
0 5
Your program printed:
Impssible
Expected:
Impossible
```

**Feedback to judge:**

> Your program fails sample 2 only because of the text it prints in the impossible case: compare your output with the expected output letter by letter.

