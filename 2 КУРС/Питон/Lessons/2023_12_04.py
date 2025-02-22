import math
def HOK(a, b):
    gcd = math.gcd(a, b)
    lcm = (a * b) // gcd
    return lcm

class MyFraction:
    def __init__(self,num,denom):
        if denom != 0:
            self._num = num // math.gcd(num, denom)
            self._denom = denom // math.gcd(num, denom)
        else:
            print("Нельзя делить на 0")


    def get_num(self):
        return self._num

    def get_denom(self):
        return self._denom

    num = property(get_num)
    denom = property(get_denom)

    def add(self,another_fraction):
        NOK = HOK(self.denom,another_fraction.denom)
        return MyFraction( (NOK // self.denom * self.num) + (NOK // another_fraction.denom * another_fraction.num) , NOK)
    def sub(self,another_fraction):
        NOK = HOK(self.denom, another_fraction.denom)
        return MyFraction( (NOK // self.denom * self.num) - (NOK // another_fraction.denom * another_fraction.num) , NOK)
    def mul(self,another_fraction):
        return MyFraction(self.num * another_fraction.num,self.denom * another_fraction.denom)
    def div(self,another_fraction):
        return MyFraction(self.num * another_fraction.denom,self.denom * another_fraction.num)
    def print(self):
        print(f'{self.num}/{self.denom}')



mf1 = MyFraction(2, 4)
mf1.print() # > 1/2
mf2 = MyFraction(-2, 6)
mf2.print() # > -1/3
mf3 = mf1.add(mf2)
mf1.print() # > 1/2
mf2.print() # > -1/3
mf3.print() # > 5/6
print(mf1.num, mf1.denom) # > 1 2
mf = MyFraction(1, 0) # Деление на ноль в конструкторе
mf1.div(MyFraction(0, 1)) # Деление на ноль в методе div
mf4 = MyFraction(2, -6)
mf4.print() # > -1/3
mf5 = MyFraction(-2, -6)
mf5.print() # > 1/3

