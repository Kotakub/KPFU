from math import sqrt
def z(M): #1)
    return len(M) == len([a for a in M if a > 0])
def zz(M): #2)
    return len([a for a in M if a % 2 == 0]) > 0

def zzz(M,A,B,S): #3)
    if B < 0:
        B = len(M) + B
    if A < 0:
        A = len(M) + A
    if B > len(M):
        B = len(M)
    if A > len(M):
        A = len(M)
    if A < 0:
        A = 0
    if B < -1:
        B = -1
    M = [M[i] for i in range(A,B,S)]
    return M

def zzzz(M): #4)
    n = []
    m = [n.append(a) for a in M if a not in n]
    return n

#5)
def common(a):
    n = []
    for i in range(2,round(sqrt(a)) + 1):
        if ((a % i == 0) and (i not in n)):
            return False
    return True



def zzzzz(M):
    M =  [a for a in M if common(a)]
    return M


def zzzzzz(L): #6)
    return ([a for a in L if 'a' in a])

def zzzzzzz(K):
    return []





l = ['apple','banana','kiwi','mango']
m = [1,2,3,4,5,1,2,3]
k = [1,-2,3,0,5]
a, b, s = 1,100,1;
print(z(m))
print(zz(m))
print(zzz(m,a,b,s))
print(zzzz(m))
print(zzzzz(m))
print(zzzzzz(l))
print(zzzzzzz(k))
