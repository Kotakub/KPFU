#0)
s1 = '  ankbo sda d  dasd   '
s2 = ''
state = 0
for c in s1:
    if state == 0:
        if c == ' ':
            s2 += c
        else:
            s2 += c
            state = 1
    elif state == 1:
        if c == ' ':
            state = 2
        else:
            s2 += c
    else:
        if c != ' ':
            s2 += ' ' + c
            state = 1
print(repr(s1))
print(repr(s2))
#1)
s1 = '  ankbo sda d  dasd   '
s2 = ''
state = 0
for c in s1:
    if state == 0:
        if c != ' ':
            s2 += c
            state = 1
    elif state == 1:
        if c == ' ':
            state = 2
        else:
            s2 += c
    else:
        if c != ' ':
            s2 += ' ' + c
            state = 1
print(repr(s1))
print(repr(s2))
#2)
#4x^3 + 3x - 2 == 4*x^3 + 3*x - 2
x = 1
s = '4x^3 + 3x - 2'
s = s.replace(' ','').replace('x','*x').replace('-*','-').replace('+*','+').replace('/*','/').replace('^*','^')
p = []
state = 0
num = ''
for c in s + ' ':
    if state == 0:
        if '0' <= c <= '9':
            num += c
        else:
            state = 1
            p.append(int(num))
            if c == 'x':
                p.append(x)
            else:
                p.append(c)
            num = ''
    elif state == 1:
        if '0' <= c <= '9':
            num += c
            state = 0
        else:
            if c == 'x':  p.append(x)
            else: p.append(c)



#print(s,'\n',p)