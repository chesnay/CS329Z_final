#!/usr/bin/python3

n = int(input())
print(((1 << (n * (n - 1) // 2)) + n - 1) % (10 ** 9 + 7))