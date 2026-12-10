n, a, b = map(int, input().split())
 
print(((a-1)^(b-1)).bit_length() % (n.bit_length()-1) or 'Final!')