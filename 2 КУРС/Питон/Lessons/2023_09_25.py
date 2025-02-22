#1
s = "aba"
s2 = s.replace(' ','')
k = 0
if len(s) % 2 == 0:
    k = 1
if s2 == s2[::-1]:
    print("Да")
else:
    print("Нет")

if s2[:len(s)//2 - k] == s2[-1:(len(s)//2):-1]:
    print("Да")
else:
    print("Нет")


#2
a = [1,2,3,4,5,6,7,8]
print(a)
for i in range(len(a)//2):
    a[i],a[-(i+1)] = a[-(i+1)],a[i]
print (a)
a = a[-1::-1]
print(a)


#3
n = int(input("Введите кол-во элементов: "))
print("Введите элементы: ")
a = []

for i in range(n):
    a.append(int(input()))

k1 = int(input("Введите k1: "))
k2 = int(input("Введите k2: "))

print(a)

for i in range((k2-k1)//2+1):
    a[k1+i],a[k2-i] = a[k2-i],a[k1+i]

print (a)

if k1 == 0:
    a[k1:k2+1] = a[k2::-1]
else:
    a[k1:k2+1] = a[k2:k1-1:-1]
print(a)