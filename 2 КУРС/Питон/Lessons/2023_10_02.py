def a1 (s):
    s = s.strip(' ')
    s = s.split(' ')
    ss = ' '.join([i for i in s if i != ''])
    return ss

def b1(s):
    s = s.strip(' ')
    while '  ' in s:
        s = s.replace('  ',' ')

    return s

sp = '\n189831\n   \n   v88208   \n 8280\n '
s = input()
print(repr(a1(sp)))
print(a1(sp))