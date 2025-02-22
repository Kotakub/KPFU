
print("1)")
a = [1,2,3,3,1]
b = []
for i in a:
    if i not in b:
        print(i, '-',a.count(i))
        b.append(i)

print("2)")
b = []
B = ''
s = 'Hello ;'
for i in s.lower():
    if i not in b and i != ' ':
        print(i, '-', s.lower().count(i))
        b.append(i)

for i in s.lower():
    if i not in B and i != ' ':
        print(i, '-', s.lower().count(i))
        B += i

print("3)")

n = int(input("Enter n:"))
a = []
for i in range(n):
    a.append(int(input()))
print(a)
"""
#1
for i in range(a.count(0)):
    a.append(a.pop(a.index(0)))
"""
#2
for i in range(a.count(0)):
    for j in range(a.index(0)+1,n):
        a[j],a[j-1] = a[j-1],a[j]
print(a)