def main():
    s = input()
    if s.count("KK") > s.count("VKK") or s.count("VV") > s.count("VVK") or s.find("KKKV") > -1 or s.find("VVVK") > -1:
            print(s.count("VK") + 1)
    else:
        print(s.count("VK"))


main()