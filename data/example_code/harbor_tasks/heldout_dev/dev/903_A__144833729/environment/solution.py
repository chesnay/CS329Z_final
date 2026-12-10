for _ in range(0, int(input())):
    print(["NO", "YES"][(int(input()) % 3) % 7 == 0])