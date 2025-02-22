a = [1,2,3,4,1,2,2]
b = 1
k = 0
for i in a:
    if i == b:
        k+=1
print('1)', k)

maxk = 0
maxi = 0
for i in a:
    k = 0
    for j in a:
        if i == j:
            k+=1
    if maxk < k:
        maxi = i
        maxk = k
print('2)',maxi)

maxk = 0
maxi = ''
s = 'aAbskjqJj'
for i in s:
    k = 0
    for j in s:
        if i.lower() == j.lower():
            k+=1
        if maxk < k:
            maxi = '' + i
            maxk = k
print('3)', maxi)



n = int(input("enter n: "))
m = [0]*n
mm = [0]*n
for i in range(n):
    m[i] = int(input())



