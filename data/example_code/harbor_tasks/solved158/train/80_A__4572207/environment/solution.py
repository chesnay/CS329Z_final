#!/usr/bin/python3

def readln(): return tuple(map(int, input().split()))

simple = [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,49,51]
n, m = readln()
print('YES' if simple[simple.index(n) + 1] == m else 'NO')