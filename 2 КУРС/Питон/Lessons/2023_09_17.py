a = 'HeLlo'
aa = 'L'

b = 'Пример простого текста'
gl = 'ауоыиэяюёе'

c = '())'

d = 'А роза упала на лапу Азора'

e = ''

#1)
count = 0
for i in a:
     if aa.lower() == i.lower():
        count += 1
print ('1)',count)

#2)
count = 0
for i in b:
    if i in gl:
        count += 1
print ('2)',count)


# 3)
count = 0

for i in c:
    if i == '(':
        count += 1
    elif i == ')':
        count -= 1
print('3)',count == 0)

#4)
d = d.replace(' ','')
dd = d.lower()
for i in range(len(d)//2):
    if dd[i] != dd[-(i+1)]:
        print('No')
        break
else:
    print('Yes')

#5)

ee = e.replace('\n' ,'  ')
ee = ee.replace('\t' ,'  ')
countl = 0
countr = len(e)-1
for i in range(len(e)):
    if ee[i] != ' ':
        countl = i
        break
for i in range(len(e)):
    if ee[-(i+1)] != ' ':
        countr = len(e) - i
        break
ee = ''
for i in range(countl,countr):
    ee += e[i]
e = ee
print(e)

