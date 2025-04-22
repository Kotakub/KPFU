from itertools import combinations

class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"


class Quadrilateral:
    def __init__(self, p1, p2, p3, p4):
        self.points = (p1, p2, p3, p4)

    def __repr__(self):
        return f"Quadrilateral({self.points[0]}, {self.points[1]}, {self.points[2]}, {self.points[3]})"


def parse_file(filename):
    vertices = []
    quadrilaterals = []

    with open(filename, 'r') as file:
        for line in file:
            line = line.strip()
            if line.startswith('v'):
                # Обработка строки с вершиной
                coords = line[2:-1].split(',')  # Извлекаем координаты из скобок
                x, y = map(float, coords)
                vertices.append(Point(x, y))
            elif line.startswith('f'):
                # Обработка строки с гранью
                indices = line[2:-1].split(',')  # Извлекаем индексы из скобок
                face_indices = [int(index) - 1 for index in indices]  # Приводим к 0-индексации
                
                # Генерируем все возможные четырехугольники из вершин грани
                for quadrilateral_indices in combinations(face_indices, 4):
                    p1 = vertices[quadrilateral_indices[0]]
                    p2 = vertices[quadrilateral_indices[1]]
                    p3 = vertices[quadrilateral_indices[2]]
                    p4 = vertices[quadrilateral_indices[3]]
                    quadrilaterals.append(Quadrilateral(p1, p2, p3, p4))

    return quadrilaterals


# Пример использования
filename = '/Users/kamil/Desktop/KPFU/3 КУРС/Комп графика/Лаб 1/lab1.txt'  # Укажите имя вашего файла
quadrilaterals = parse_file(filename)

for quadrilateral in quadrilaterals:
    print(quadrilateral)