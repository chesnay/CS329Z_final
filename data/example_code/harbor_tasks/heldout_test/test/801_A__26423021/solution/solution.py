s = input().split('VK')

print(len(s)-1 + any('VV' in w or 'KK' in w for w in s))