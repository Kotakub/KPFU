#3
print('3)')
n = 17
digits = ''.join([str(i) for i in range(1,n+1)])

count3 = {}
count3[0] = 0
for d in digits:
    count3[int(d)] = count3.get(int(d),0) + 1

print(', '.join([f'{i}:{count3.get(i)}' for i in range(10)]))


#1
print('1)')
s1 = 'текст!'
count1 = {}
for c in s1:
    count1[c] = count1.get(c,0) + 1
for c in count1:
    print(f'{c} {count1.get(c)}')


#2
print('2)')
s2 = 'текст попа Текст попа попа спаржа текст текс текст'
s2list = s2.lower().split()
count2 = {}
for s in s2list:
    count2[s] = count2.get(s,0) + 1
print(', '.join([f'{i}:{count2.get(i)}' for i in count2]))