# 1)

#множество
print("1)")
n = 5
num = [1,2,4,3,1]
num.sort()
s = set(num)
num = sorted(s) + [0]*(len(num) - len(s))
print(num)


#словарь
num = [1,2,4,3,1]
num.sort()
snum = {}
for i in num:
    snum[i] = snum.get(i)
num = list(snum) + [0]*(len(num) -len(snum))
print(num)

# 2)
print("2)")
def Ex2(num):
    ex = set()
    for i in range(len(num)):
        if num[i] in ex:
            return i
        ex.add(num[i])
    return False


num = [1,2,3,4,5,6,9]
print(num)
print(Ex2(num))

# 3)
print("3)")
num = [1,2,3,4,5,6,8]
n = len(num)
print(num)

s = set(num)
if len(s) == len(num) and set(range(1,n+1)) == s:
    print("ДА")
else:
    print("НЕТ")

# 4)
def Ex4(s):
    ex = set()
    for c in s:
        if c in ex:
            return False
        ex.add(c)
    return True
s = 'as d  fgh jkl  ;'
print(s)
print(Ex4(s.replace(' ','')))

# 5)
glassnie = 'auioe'
