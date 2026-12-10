def main():
    a, ta = map(int, input().split())
    b, tb = map(int, input().split())
    h, m = map(int, input().split(':'))
    t = h * 60 + m + b - 300
    print(max(min(t + ta - 1, 1140) // b - max((t - tb), 0) // b, 0))


if __name__ == '__main__':
    main()