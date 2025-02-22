from math import sqrt
def casual(n):
    for i in range(2,round(sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True



#1
numbers = [0,1,2,3,4,5,6]
print(all([numbers[i] % 2 == 0 for i in range(0,len(numbers),2)]))

#2
glasnie = 'oiuea'
s2 = 'anomivebe'
print(f'2) {all([s2[i] in glasnie for i in range(0,len(s2),2)])}')

#3
glasnie = 'oiuea'
s2 = 'n oiiuepe'
s2 = s2.lower()
print(f'3) {any([("a" <= s2[i] <= "z" and s2[i] not in glasnie) for i in range(1,len(s2),2)])}')

#4
numbers = [1,2,3,4,5,6,7,8]
print(f'4) {all(i in numbers for i in range(1,len(numbers)+1))}')

#5
numbers = [1,3,5,7,9,11]
print(f'5) {all([casual(n) for n in numbers])}')

#6
d = {}
d[0] = 1
d[1] = 2
d[2] = 3
print(f'6) {sum(i[0] for i in d)}')

