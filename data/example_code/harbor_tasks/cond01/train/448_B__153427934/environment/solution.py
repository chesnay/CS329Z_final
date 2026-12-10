from operator import indexOf

s = input();
t = input();
l1 = len(s);
l2 = len(t);
dict1 = {'x': 3};
dict2 = {'x': 3};
count = 0;

for i in range(l2):
   if t[i] not in s or l2>l1:
      print('need tree');
      break;
   elif i == l2-1:
      if l1 == l2:
         for n in range(l1):
            if s[n] not in dict1:
               dict1[s[n]] = 1;
            else: dict1[s[n]]+=1;

            if t[n] not in dict2:
               dict2[t[n]] = 1;
            else: dict2[t[n]]+=1;

         if dict1 == dict2: print('array');
         else: print('need tree');
      else:
         k = s[indexOf(s, t[0])+1:];
         for j in range(1, l2):
            if t[j] not in k:
               print('both');
               break;
            else:
               count+=1;
               k = k[indexOf(k, t[j])+1:];
      if count == l2-1: print('automaton');