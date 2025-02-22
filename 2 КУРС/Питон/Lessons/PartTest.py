x = 1
s = '4x^3 + 3x - 2'
state = 0 #Поиск и составление числа
#0 - поиск числа
#1 - ^
#2 - * и x
#3 - + и -
prevstate = 0
n = '0123456789'
num1 = ''
num2 = ''
for c in s:
    if state == 0:
        if c in n:
            num1 += c
        else:
            if c == '^':
                prevstate = state
                state = 1
            elif c == '*' or c == 'x':
                prevstate = state
                state = 2
            elif c == '+' or c == '-':
                prevstate = state
                state = 3
    if state == 1:
        if c in n:
            num2 += c
    

step = 2
umn = (2,step)
step = 3
print(umn)

