import math
import matplotlib.pyplot as plt

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"
    
    def leng(self, other):
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2)**0.5

class Triangle:
    def __init__(self, point1, point2, point3):
        self.point1 = point1
        self.point2 = point2
        self.point3 = point3

    def area(self):
        a = self.point1.leng(self.point2)
        b = self.point2.leng(self.point3)
        c = self.point3.leng(self.point1)
        p = (a + b + c) / 2
        return (p * (p - a) * (p - b) * (p - c))**0.5
    
    def __repr__(self):
        return f"Triangle(point1={self.point1}, point2={self.point2}, point3={self.point3})"

class Multiangle:
    def __init__(self, point1, point2, point3, point4, area):
        self.point1 = point1
        self.point2 = point2
        self.point3 = point3
        self.point4 = point4
        self.isVipuk = self.Vipuk()
        self.area = area
    
    def Vipuk(self):
        point1 = self.point1
        point2 = self.point2
        point3 = self.point3
        point4 = self.point4

        x1, y1 = HelpfullFunction(point1, point2) #ab
        x2, y2 = HelpfullFunction(point2, point3) #bc
        x3, y3 = HelpfullFunction(point3, point4) #cd
        x4, y4 = HelpfullFunction(point4, point1) #da
        k = 0
        isVipuk = False

        if x1*y2 - y1*x2 < 0: # ab bc
            k += 1
        if x2*y3 - y2*x3 < 0: # bc cd
            k += 1
        if x3*y4 - y3*x4 < 0: # cd da
            k += 1
        if x4*y1 - y4*x1 < 0: # da ab
            k += 1
        if k == 0 or k == 4:
            isVipuk = True
        return isVipuk

    def __repr__(self):
        return f"Multiangle(point1={self.point1}, point2={self.point2}, point3={self.point3}, point4={self.point4})"

def Draw(triangles):
    for tr in triangles:
        x1 = tr.point1.x 
        y1 = tr.point1.y 
        x2 = tr.point2.x 
        y2 = tr.point2.y 
        x3 = tr.point3.x 
        y3 = tr.point3.y 
        plt.plot([x1,x2], [y1,y2], marker='o', color='blue', linestyle='-')
        plt.plot([x2,x3], [y2,y3], marker='o', color='blue', linestyle='-')
        plt.plot([x3,x1], [y3,y1], marker='o', color='blue', linestyle='-')


    # Показ графика
    plt.grid()
    plt.show()    

def Unpack():

    with open('/Users/kamil/Desktop/KPFU/3 КУРС/Комп графика/Лаб 1/teapot.obj', 'r') as file:
        s = file.readlines()
        file.close()


    alredyExistTriangles = []
    points = []
    triangles = []
    for c in s:
        if c[0] == 'v':
            cord = c.replace('v','').split()
            points.append(Point(float(cord[0]), float(cord[1])))
        if c[0] == 'f':
            dots = c.replace('f','').split()
            triang = sorted([dots[0], dots[1], dots[2]])
            if triang not in alredyExistTriangles:
                triangles.append(Triangle(points[int(dots[0])-1], points[int(dots[1])-1], points[int(dots[2])-1]))
                alredyExistTriangles.append(triang)
    return points, triangles

def HelpfullFunction(pointStart, pointEnd):
    x = pointEnd[0] - pointStart[0]
    y = pointEnd[1] - pointStart[1]
    return x, y

points, triangles = Unpack()

multianglesAlreadyExist = []
multiangles = []
minareanevikup = 10
maxareavipuk = 0
for i in range(len(triangles)):
    for j in range(i+1,len(triangles)):
        trp1 = {((triangles[i].point1.x, triangles[i].point1.y)), ((triangles[i].point2.x, triangles[i].point2.y)), ((triangles[i].point3.x, triangles[i].point3.y))}
        trp2 = {((triangles[j].point1.x, triangles[j].point1.y)), ((triangles[j].point2.x, triangles[j].point2.y)), ((triangles[j].point3.x, triangles[j].point3.y))}
        copyies = list(trp1.intersection(trp2))
        diff = list(trp1.symmetric_difference(trp2))
        
        if len(copyies) == 2:
            multiangle = Multiangle(diff[0], copyies[0], diff[1], copyies[1], triangles[i].area() + triangles[j].area())
            multiangles.append(multiangle)

for multiangle in multiangles:
    if multiangle.isVipuk:
        maxareavipuk = max(multiangle.area, maxareavipuk)
    else:
        minareanevikup = min(multiangle.area, minareanevikup )
            

print(f'Площадь наибольшего выпуклого многоугольника: {maxareavipuk}')
print(f'Площадь наименьшего НЕвыпуклого многоугольника: {minareanevikup}')
print(f'Количество многоугольников: {len(multiangles)}')