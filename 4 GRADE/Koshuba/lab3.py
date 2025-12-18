import numpy as np
import matplotlib.pyplot as plt
import math
from scipy.spatial.distance import cdist
import sys


class DetailedLogger:
    """Класс для подробного логирования шагов решения"""

    def __init__(self):
        self.step_counter = 1
        self.substep_counter = 1

    def step(self, title):
        print(f"\n{'='*100}")
        print(f"ШАГ {self.step_counter}: {title}")
        print(f"{'='*100}")
        self.step_counter += 1
        self.substep_counter = 1

    def substep(self, title):
        print(f"\n{self.substep_counter}. {title}")
        print("-" * 80)
        self.substep_counter += 1

    def info(self, message):
        print(f"   ℹ {message}")

    def result(self, message):
        print(f"   ✓ {message}")

    def warning(self, message):
        print(f"   ⚠ {message}")

    def matrix(self, name, matrix, format_str="8.2f"):
        print(f"\n   Матрица {name}:")
        n = matrix.shape[0]
        print("   " + " " * 8, end="")
        for j in range(n):
            print(f"{j:8d}", end="")
        print()
        print("   " + "-" * (8 + n * 8))

        for i in range(n):
            print(f"   {i:3d} |", end="")
            for j in range(n):
                if i == j and name == "C":
                    print(f"{0:8.2f}", end="")  # диагональ для матрицы расстояний
                else:
                    value = matrix[i, j]
                    if name == "t" and value < 0 and i != 0 and j != 0:
                        print(
                            f"\033[92m{value:{format_str}}\033[0m", end=""
                        )  # зеленый для отрицательных t
                    else:
                        print(f"{value:{format_str}}", end="")
            print()


# Инициализируем логгер
log = DetailedLogger()

# ============================================================================
# ШАГ 1: Генерация случайных узлов с ЦЕЛЫМИ координатами
# ============================================================================
log.step("ГЕНЕРАЦИЯ СЛУЧАЙНЫХ УЗЛОВ С ЦЕЛЫМИ КООРДИНАТАМИ")

R = 20
n = 10  # количество дополнительных узлов

log.substep("Параметры задачи")
log.info(f"Радиус области: R = {R}")
log.info(f"Количество периферийных узлов: n = {n}")
log.info(f"Всего узлов будет: {n + 1} (включая центральный)")
log.info("Координаты будут целыми числами!")

# Генерируем точки с целыми координатами внутри круга радиуса R
np.random.seed(42)  # для воспроизводимости
points = []
log.info("Генерируем случайные точки с целыми координатами внутри круга радиуса R...")

# Список возможных целых координат от -R до R
possible_coords = list(range(-R, R + 1))

for i in range(n):
    attempts = 0
    while True:
        x = np.random.choice(possible_coords)
        y = np.random.choice(possible_coords)
        attempts += 1
        if x**2 + y**2 <= R**2:
            points.append((int(x), int(y)))  # Явно преобразуем в int
            log.info(f"Узел {i+1}: ({x}, {y}) - успешно (попыток: {attempts})")
            break
        if attempts > 100:  # Защита от бесконечного цикла
            # Если долго не получается, берем любую точку на окружности
            angle = np.random.uniform(0, 2 * np.pi)
            x = int(R * np.cos(angle))
            y = int(R * np.sin(angle))
            points.append((x, y))
            log.info(
                f"Узел {i+1}: ({x}, {y}) - выбрана точка на границе (после 100 попыток)"
            )
            break

# Добавляем центральный узел (0, 0) в начало
points = [(0, 0)] + points

log.substep("Итоговые координаты всех узлов (целые числа)")
for i, (x, y) in enumerate(points):
    if i == 0:
        log.result(f"Узел {i} (центральный): x = {x:3d}, y = {y:3d}")
    else:
        distance_to_center = math.sqrt(x**2 + y**2)
        log.result(
            f"Узел {i}: x = {x:3d}, y = {y:3d}, расстояние до центра = {distance_to_center:.2f}"
        )

# ============================================================================
# ШАГ 2: Вычисление нагрузок a_i
# ============================================================================
log.step("ВЫЧИСЛЕНИЕ НАГРУЗОК a_i")

log.substep("Формула для вычисления нагрузок")
log.info("a_i = 3 * |sin(i)|, где i - номер узла")

a = []
log.info("Вычисляем нагрузки для каждого узла:")

for i in range(len(points)):
    ai = 3 * abs(math.sin(i))
    a.append(ai)
    if i == 0:
        log.info(
            f"a_{i} = 3 * |sin({i})| = 3 * |{math.sin(i):.4f}| = {ai:.4f} (центральный узел)"
        )
    else:
        log.info(f"a_{i} = 3 * |sin({i})| = 3 * |{math.sin(i):.4f}| = {ai:.4f}")

log.substep("Итоговые нагрузки всех узлов")
total_load = sum(a[1:])
log.result(f"Общая нагрузка всех периферийных узлов: {total_load:.4f}")
log.result(f"Средняя нагрузка на узел: {total_load/n:.4f}")
log.result(f"Максимальная нагрузка: {max(a[1:]):.4f} (узел {np.argmax(a[1:])+1})")
log.result(f"Минимальная нагрузка: {min(a[1:]):.4f} (узел {np.argmin(a[1:])+1})")

# ============================================================================
# ШАГ 3: Построение матрицы расстояний C
# ============================================================================
log.step("ПОСТРОЕНИЕ МАТРИЦЫ РАССТОЯНИЙ C")

log.substep("Формула для вычисления расстояний")
log.info("c_ij = √((x_j - x_i)² + (y_j - y_i)²)")
log.info("Так как координаты целые, расстояния могут быть иррациональными")
log.info("Матрица C симметрична: c_ij = c_ji")
log.info("Диагональные элементы равны 0: c_ii = 0")

points_array = np.array(points, dtype=float)  # Преобразуем в float для вычислений
C = cdist(points_array, points_array, metric="euclidean")

log.substep("Полная матрица расстояний C")
log.matrix("C (расстояний)", C)

# Проверяем свойства матрицы
log.substep("Проверка свойств матрицы C")
for i in range(len(points)):
    for j in range(i + 1, len(points)):
        if abs(C[i, j] - C[j, i]) > 1e-10:
            log.warning(
                f"Нарушение симметрии: C[{i},{j}] = {C[i,j]:.6f}, C[{j},{i}] = {C[j,i]:.6f}"
            )

for i in range(len(points)):
    if abs(C[i, i]) > 1e-10:
        log.warning(f"Диагональный элемент не нуль: C[{i},{i}] = {C[i,i]:.6f}")

log.result("Матрица C построена корректно")

# ============================================================================
# ШАГ 4: Алгоритм Краскала без ограничений
# ============================================================================
log.step("АЛГОРИТМ КРАСКАЛА (без ограничений)")


def kruskal_algorithm(distance_matrix, log):
    n = len(distance_matrix)

    log.substep("1. Составление списка всех возможных ребер")
    edges = []
    for i in range(n):
        for j in range(i + 1, n):
            edges.append((distance_matrix[i, j], i, j))

    log.info(f"Всего возможных ребер: {len(edges)}")
    log.info(f"Из них нужно выбрать {n-1} ребер для MST")

    log.substep("2. Сортировка ребер по возрастанию стоимости")
    edges.sort()
    log.info("Первые 15 самых коротких ребер:")
    for idx, (weight, u, v) in enumerate(edges[:15]):
        log.info(f"   {idx+1:2d}. Ребро ({u}, {v}): стоимость = {weight:.2f}")

    log.substep("3. Инициализация структур для поиска циклов")
    log.info("Используем систему непересекающихся множеств (DSU)")
    log.info("Каждый узел изначально в своем множестве")
    parent = list(range(n))
    rank = [0] * n

    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    def union(x, y):
        root_x = find(x)
        root_y = find(y)
        if root_x != root_y:
            if rank[root_x] > rank[root_y]:
                parent[root_y] = root_x
            elif rank[root_x] < rank[root_y]:
                parent[root_x] = root_y
            else:
                parent[root_y] = root_x
                rank[root_x] += 1
            return True
        return False

    log.substep("4. Построение минимального остовного дерева")
    mst_edges = []
    total_cost = 0
    added_edges = 0

    log.info(
        "Последовательно добавляем самые короткие ребра, если они не создают циклов:"
    )

    for weight, u, v in edges:
        if union(u, v):
            mst_edges.append((u, v, weight))
            total_cost += weight
            added_edges += 1
            log.info(f"   Добавлено ребро ({u}, {v}) стоимостью {weight:.2f}")

            if added_edges == n - 1:
                log.info(f"   ✓ Достигнуто необходимое количество ребер: {n-1}")
                break

    return mst_edges, total_cost


mst_edges, total_cost_no_constraints = kruskal_algorithm(C, log)

log.substep("5. Результат работы алгоритма Краскала")
log.result(f"Количество ребер в MST: {len(mst_edges)}")
log.result(f"Суммарная стоимость MST: {total_cost_no_constraints:.2f}")

log.info("Все рёбра минимального остовного дерева:")
for idx, (u, v, w) in enumerate(mst_edges):
    log.info(f"   {idx+1:2d}. Ребро ({u}, {v}): стоимость = {w:.2f}")

# ============================================================================
# ШАГ 5: Визуализация MST без ограничений
# ============================================================================
log.step("ВИЗУАЛИЗАЦИЯ МИНИМАЛЬНОГО ОСТОВНОГО ДЕРЕВА")


def plot_graph(points, edges, title, filename=None):
    fig, ax = plt.subplots(figsize=(14, 12))

    # Рисуем круг радиуса R
    circle = plt.Circle(
        (0, 0), R, color="gray", fill=False, linestyle="--", alpha=0.3, linewidth=2
    )
    ax.add_artist(circle)

    # Рисуем сетку по целым координатам
    ax.set_xticks(range(-R, R + 1, 2))
    ax.set_yticks(range(-R, R + 1, 2))
    ax.grid(True, alpha=0.2, linestyle="-", linewidth=0.5)

    # Рисуем точки
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]

    # Центральный узел другим цветом
    ax.scatter(
        x_coords[0],
        y_coords[0],
        c="red",
        s=400,
        label="Центральный узел (0)",
        zorder=10,
        edgecolors="black",
        linewidth=2,
    )
    ax.scatter(
        x_coords[1:],
        y_coords[1:],
        c="blue",
        s=200,
        label="Периферийные узлы",
        zorder=10,
        edgecolors="black",
        linewidth=1,
    )

    # Рисуем ребра
    for u, v, w in edges:
        ax.plot(
            [points[u][0], points[v][0]],
            [points[u][1], points[v][1]],
            "b-",
            linewidth=3,
            alpha=0.7,
            zorder=5,
        )
        # Подписываем стоимость ребра
        mid_x = (points[u][0] + points[v][0]) / 2
        mid_y = (points[u][1] + points[v][1]) / 2
        # Смещаем подпись немного от центра ребра для читаемости
        dx = points[v][0] - points[u][0]
        dy = points[v][1] - points[u][1]
        length = math.sqrt(dx**2 + dy**2)
        if length > 0:
            offset_x = -dy * 0.1
            offset_y = dx * 0.1
        else:
            offset_x, offset_y = 0, 0

        ax.text(
            mid_x + offset_x,
            mid_y + offset_y,
            f"{w:.1f}",
            fontsize=10,
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor="yellow",
                alpha=0.9,
                edgecolor="gray",
            ),
            zorder=15,
            ha="center",
            va="center",
        )

    # Добавляем подписи к узлам с нагрузками
    for i, (x, y) in enumerate(points):
        if i == 0:
            label = f"{i}"
            color = "red"
        else:
            label = f"{i}\na={a[i]:.2f}"
            color = "blue"

        # Смещаем подпись от точки
        offset = 0.8
        ax.text(
            x,
            y + offset,
            label,
            fontsize=11,
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.4", facecolor="white", alpha=0.95, edgecolor=color
            ),
            color=color,
            fontweight="bold",
            zorder=20,
        )

    ax.set_xlabel("Координата X", fontsize=14)
    ax.set_ylabel("Координата Y", fontsize=14)
    ax.set_title(title, fontsize=16, fontweight="bold", pad=20)
    ax.set_aspect("equal")
    ax.legend(fontsize=12, loc="upper right")

    # Устанавливаем границы
    margin = 1
    ax.set_xlim(-R - margin, R + margin)
    ax.set_ylim(-R - margin, R + margin)

    plt.tight_layout()

    if filename:
        plt.savefig(filename, dpi=150, bbox_inches="tight")

    plt.show()


log.info("Строим визуализацию...")
plot_graph(
    points,
    mst_edges,
    "Минимальное остовное дерево (алгоритм Краскала)\nБез ограничений",
)

# ============================================================================
# ШАГ 6: Алгоритм Ежи-Вильямса с ограничениями (с вычислением потоков)
# ============================================================================
log.step("АЛГОРИТМ ЕЖИ-ВИЛЬЯМСА (с ограничениями и потоками)")

log.substep("Параметры ограничений")
d = 4
log.info(f"Ограничение на нагрузку: d = {d}")
log.info("Правило: сумма нагрузок соединенных узлов не должна превышать d")
log.info("Это ограничение на максимальную нагрузку на соединение")

log.substep("1. Построение матрицы t")
log.info("Формула: t_ij = c_ij - c_i0")
log.info("где: c_ij - расстояние между узлами i и j")
log.info("      c_i0 - расстояние от узла i до центра (0)")
log.info("t_ij < 0 означает экономию при замене прямой связи i-0 на связь i-j")
log.info("t_ij = 0 для первой строки и первого столбца (связи с центром)")

t = np.zeros_like(C)
# Первая строка и первый столбец - нули
t[0, :] = 0
t[:, 0] = 0

for i in range(1, len(points)):
    for j in range(1, len(points)):
        if i != j:
            t[i, j] = C[i, j] - C[i, 0]

log.matrix("t (экономии)", t)

log.substep("2. Анализ матрицы t")
negative_count = np.sum(t[1:, 1:] < 0)
positive_count = np.sum(t[1:, 1:] > 0)
zero_count = np.sum(t[1:, 1:] == 0) - (len(points) - 1)  # вычитаем диагональ

log.info(f"Статистика матрицы t (без первой строки/столбца):")
log.info(f"  Отрицательных элементов (экономия): {negative_count}")
log.info(f"  Положительных элементов (доп. затраты): {positive_count}")
log.info(f"  Нулевых элементов (кроме диагонали): {zero_count}")

# Находим наиболее выгодные замены
replacements = []
for i in range(1, len(points)):
    for j in range(1, len(points)):
        if i != j and t[i, j] < 0:
            replacements.append((t[i, j], i, j))

replacements.sort()  # сортируем по возрастанию (самые отрицательные первыми)

log.info(f"\nНайдено {len(replacements)} возможных замен с отрицательным t")
log.info("Топ-15 наиболее выгодных замен (наибольшая экономия):")
for idx, (t_val, i, j) in enumerate(replacements[:15]):
    economy = -t_val
    log.info(f"   {idx+1:2d}. t_({i},{j}) = {t_val:6.2f} (экономия: {economy:6.2f})")

log.substep("3. Начальная конфигурация")
log.info("В начальный момент все узлы соединены напрямую с центром")
initial_edges = [(i, 0, C[i, 0]) for i in range(1, len(points))]
initial_cost = sum(C[i, 0] for i in range(1, len(points)))
log.info(f"Начальная стоимость: {initial_cost:.2f}")
log.info(f"Начальные рёбра ({len(initial_edges)} шт.):")
for i, (u, v, w) in enumerate(initial_edges):
    log.info(
        f"   {i+1:2d}. Ребро ({u}, {v}): стоимость = {w:6.2f}, нагрузка = {a[u]:.4f}"
    )

log.substep("4. Итеративное улучшение конфигурации")
edges = initial_edges.copy()
replacements_applied = 0
total_savings = 0

# Структуры для хранения состояния сети
node_to_center_connection = {
    i: i for i in range(len(points))
}  # каждый узел подключен к центру напрямую
edge_flows = {}  # (u, v) -> поток
# Инициализируем потоки для начальной конфигурации
for u, v, w in edges:
    if v == 0:  # прямое подключение к центру
        edge_flows[(u, v)] = a[u]


# Вспомогательные функции
def get_node_load_to_center(node):
    """Получить суммарную нагрузку, которую узел несет к центру"""
    total = a[node]
    # Ищем все узлы, которые подключены через этот узел
    for (u, v), flow in edge_flows.items():
        if v == node and u != 0:  # u подключен к центру через node
            total += a[u]
    return total


def get_connection_path(node):
    """Получить путь подключения узла к центру"""
    path = [node]
    current = node

    while current != 0:
        # Ищем, к кому подключен текущий узел
        found = False
        for (u, v), flow in edge_flows.items():
            if u == current and v != 0 and v not in path:
                current = v
                path.append(current)
                found = True
                break

        if not found:
            # Если не нашли соединение между узлами, значит подключен напрямую к центру
            if any(u == current and v == 0 for u, v, _ in edges):
                path.append(0)
                return path
            else:
                # Не подключен (не должно происходить)
                return []

    return path


def check_constraint_for_edge(u, v):
    """Проверить ограничение для ребра (u, v)"""
    if v == 0:  # прямое подключение к центру
        return get_node_load_to_center(u) <= d
    else:  # соединение между узлами
        # Нагрузка на ребро (u, v) - это нагрузка узла, который подключен через это ребро
        # Находим, какой узел подключен через это ребро
        if u in get_connection_path(v):
            # v подключен через u
            return a[v] <= d  # только нагрузка v идет по этому ребру
        else:
            # u подключен через v
            return a[u] <= d  # только нагрузка u идет по этому ребру


log.info("Последовательно применяем самые выгодные замены, проверяя ограничения:")

# Применяем замены
for iteration, (t_val, i, j) in enumerate(replacements):
    # Пропускаем, если один из узлов уже не подключен напрямую к центру
    i_direct_to_center = any(u == i and v == 0 for u, v, _ in edges)
    j_direct_to_center = any(u == j and v == 0 for u, v, _ in edges)

    if not (i_direct_to_center and j_direct_to_center):
        continue

    # Проверяем ограничение ПОСЛЕ замены
    # После замены один из узлов будет подключен через другой
    # Сначала вычисляем, через какой узел выгоднее подключать
    if a[i] <= a[j]:
        # Подключаем i через j, j остается подключенным к центру
        load_on_j_to_center = get_node_load_to_center(j) + a[i]
        load_on_edge_ij = a[i]

        # Проверяем все ограничения
        constraint1 = load_on_j_to_center <= d  # нагрузка на j->0
        constraint2 = load_on_edge_ij <= d  # нагрузка на i->j
        all_constraints_ok = constraint1 and constraint2
        node_to_keep_direct = j
        node_to_connect_through = i
    else:
        # Подключаем j через i, i остается подключенным к центру
        load_on_i_to_center = get_node_load_to_center(i) + a[j]
        load_on_edge_ij = a[j]

        # Проверяем все ограничения
        constraint1 = load_on_i_to_center <= d  # нагрузка на i->0
        constraint2 = load_on_edge_ij <= d  # нагрузка на j->i
        all_constraints_ok = constraint1 and constraint2
        node_to_keep_direct = i
        node_to_connect_through = j

    if iteration < 10:  # Детально выводим только первые 10 итераций
        log.info(
            f"\n   Итерация {iteration+1}: рассматриваем замену для узлов {i} и {j}:"
        )
        log.info(f"   Нагрузки: a_{i} = {a[i]:.4f}, a_{j} = {a[j]:.4f}")
        log.info(
            f"   Планируется подключить узел {node_to_connect_through} через узел {node_to_keep_direct}"
        )

        if a[i] <= a[j]:
            log.info(f"   После замены:")
            log.info(
                f"   - Нагрузка на ребро ({i}, {j}): {a[i]:.4f} {'✓' if a[i] <= d else '✗'}"
            )
            log.info(
                f"   - Нагрузка на ребро ({j}, 0): {get_node_load_to_center(j) + a[i]:.4f} {'✓' if get_node_load_to_center(j) + a[i] <= d else '✗'}"
            )
        else:
            log.info(f"   После замены:")
            log.info(
                f"   - Нагрузка на ребро ({i}, {j}): {a[j]:.4f} {'✓' if a[j] <= d else '✗'}"
            )
            log.info(
                f"   - Нагрузка на ребро ({i}, 0): {get_node_load_to_center(i) + a[j]:.4f} {'✓' if get_node_load_to_center(i) + a[j] <= d else '✗'}"
            )
    # ============ ДОБАВЬТЕ ЭТОТ КОД ============

    def recompute_all_flows(edges, a, points):
        """Пересчитать все потоки в сети - КОРРЕКТНАЯ ВЕРСИЯ"""
        edge_flows = {}

        # Строим граф
        n = len(points)
        graph = {i: [] for i in range(n)}
        for u, v, w in edges:
            graph[u].append((v, w))
            graph[v].append((u, w))

        # Определяем дерево с корнем в центре (0)
        parent = {0: None}  # центр не имеет родителя

        # BFS для построения дерева от центра
        visited = [False] * n
        queue = [0]
        visited[0] = True

        while queue:
            node = queue.pop(0)
            for neighbor, w in graph[node]:
                if not visited[neighbor]:
                    visited[neighbor] = True
                    parent[neighbor] = node
                    queue.append(neighbor)

        # Вычисляем потоки снизу вверх
        # Сначала собираем все узлы кроме центра
        all_nodes_except_center = list(range(1, n))

        # Сортируем узлы по удаленности от центра (сначала самые дальние)
        # Создаем функцию для вычисления глубины
        def get_depth(node):
            depth = 0
            current = node
            while current != 0 and current in parent:
                depth += 1
                current = parent[current]
            return depth

        # Сортируем узлы по глубине (от большей к меньшей)
        nodes_by_depth = sorted(all_nodes_except_center, key=lambda x: -get_depth(x))

        # Инициализируем потоки для каждого узла
        subtree_flows = {i: a[i] for i in range(n)}

        # Проходим узлы от листьев к корню
        for node in nodes_by_depth:
            if node in parent:
                p = parent[node]
                if p is not None:
                    # Поток от узла к родителю равен суммарной нагрузке поддерева узла
                    edge_flows[(node, p)] = subtree_flows[node]
                    # Добавляем поток узла к потоку родителя
                    subtree_flows[p] += subtree_flows[node]

        return edge_flows

        # ============ КОНЕЦ ДОБАВЛЕННОГО КОДА ============

    if all_constraints_ok:
        # Вычисляем экономию
        current_cost_i = next(w for u, v, w in edges if u == i and v == 0)
        current_cost_j = next(w for u, v, w in edges if u == j and v == 0)
        current_total = current_cost_i + current_cost_j

        new_cost_ij = C[i, j]
        new_cost_to_center = C[node_to_keep_direct, 0]
        new_total = new_cost_ij + new_cost_to_center

        savings = current_total - new_total

        # Сохраняем старую конфигурацию ДО изменений
        old_edges = edges.copy()
        old_flows = edge_flows.copy()

        # Удаляем старые связи
        edges = [
            edge
            for edge in edges
            if not ((edge[0] == i and edge[1] == 0) or (edge[0] == j and edge[1] == 0))
        ]

        # Добавляем новые связи
        edges.append((i, j, C[i, j]))
        edges.append((node_to_keep_direct, 0, C[node_to_keep_direct, 0]))

        # Обновляем потоки с помощью правильной функции
        edge_flows = recompute_all_flows(edges, a, points)

        # ПРОВЕРЯЕМ ВСЕ ОГРАНИЧЕНИЯ ПОСЛЕ ИЗМЕНЕНИЙ
        all_constraints_still_ok = True
        for (u, v), flow in edge_flows.items():
            if flow > d + 1e-10:
                all_constraints_still_ok = False
                log.warning(
                    f"   Нарушение после замены: ребро ({u}, {v}), поток = {flow:.4f} > {d}"
                )
                break

        if all_constraints_still_ok:
            # Замена успешна
            replacements_applied += 1
            total_savings += savings

            if iteration < 10:
                log.result(f"   Применена замена #{replacements_applied}:")
                log.result(f"     Удалены рёбра ({i}, 0) и ({j}, 0)")
                log.result(f"     Добавлено ребро ({i}, {j})")
                log.result(f"     Добавлено ребро ({node_to_keep_direct}, 0)")
                log.result(f"     Экономия на этой итерации: {savings:.2f}")
        else:
            # Откатываем изменения
            edges = old_edges
            edge_flows = old_flows
            if iteration < 10:
                log.warning(
                    f"   Замена отменена: нарушение ограничений после пересчета потоков"
                )


log.info(f"\n   ... (пропущены детали остальных итераций) ...")
log.info(f"   Всего рассмотрено {len(replacements)} возможных замен")

log.substep("5. Итоговая конфигурация с потоками")
edges_with_constraints = edges
total_cost_constraints = sum(w for _, _, w in edges_with_constraints)

# ПЕРЕСЧИТЫВАЕМ ПОТОКИ ЕЩЕ РАЗ ДЛЯ УВЕРЕННОСТИ
edge_flows = recompute_all_flows(edges_with_constraints, a, points)

# ПРОВЕРЯЕМ ВСЕ ОГРАНИЧЕНИЯ
all_constraints_satisfied = True
for (u, v), flow in edge_flows.items():
    if flow > d + 1e-10:
        log.warning(
            f"   Нарушение ограничения: ребро ({u}, {v}) поток = {flow:.4f} > {d}"
        )
        all_constraints_satisfied = False

if not all_constraints_satisfied:
    log.warning("   ВНИМАНИЕ: Итоговая конфигурация нарушает ограничения!")
    log.warning("   Рассмотрите увеличение параметра d или изменение алгоритма")

log.result(f"Применено замен: {replacements_applied}")
log.result(f"Общая экономия: {total_savings:.2f}")
log.result(f"Начальная стоимость: {initial_cost:.2f}")
log.result(f"Итоговая стоимость: {total_cost_constraints:.2f}")
log.result(
    f"Экономия относительно начальной: {initial_cost - total_cost_constraints:.2f}"
)

log.info("\nИтоговые рёбра сети с потоками:")
direct_connections = [(u, v, w) for u, v, w in edges_with_constraints if v == 0]
peripheral_connections = [(u, v, w) for u, v, w in edges_with_constraints if v != 0]

log.info(f"Прямые подключения к центру ({len(direct_connections)} шт.):")
for idx, (u, v, w) in enumerate(direct_connections):
    flow = edge_flows.get((u, v), 0)
    log.info(
        f"   {idx+1:2d}. Ребро ({u}, {v}): стоимость = {w:6.2f}, поток = {flow:6.4f}, нагрузка узла = {a[u]:.4f}"
    )

log.info(
    f"\nСоединения между периферийными узлами ({len(peripheral_connections)} шт.):"
)
for idx, (u, v, w) in enumerate(peripheral_connections):
    flow = edge_flows.get((u, v), 0)
    log.info(
        f"   {idx+1:2d}. Ребро ({u}, {v}): стоимость = {w:6.2f}, поток = {flow:6.4f}"
    )
    log.info(f"       Нагрузка узла {u}: {a[u]:.4f}")
    log.info(f"       Нагрузка узла {v}: {a[v]:.4f}")

# ============================================================================
# ШАГ 7: Визуализация сети с ограничениями (с отображением потоков)
# ============================================================================
log.step("ВИЗУАЛИЗАЦИЯ СЕТИ С ОГРАНИЧЕНИЯМИ И ПОТОКАМИ")


def plot_graph_with_flows(points, edges, edge_flows, title, filename=None):
    fig, ax = plt.subplots(figsize=(14, 12))

    # Рисуем круг радиуса R
    circle = plt.Circle(
        (0, 0), R, color="gray", fill=False, linestyle="--", alpha=0.3, linewidth=2
    )
    ax.add_artist(circle)

    # Рисуем сетку по целым координатам
    ax.set_xticks(range(-R, R + 1, 2))
    ax.set_yticks(range(-R, R + 1, 2))
    ax.grid(True, alpha=0.2, linestyle="-", linewidth=0.5)

    # Рисуем точки
    x_coords = [p[0] for p in points]
    y_coords = [p[1] for p in points]

    # Центральный узел другим цветом
    ax.scatter(
        x_coords[0],
        y_coords[0],
        c="red",
        s=400,
        label="Центральный узел (0)",
        zorder=10,
        edgecolors="black",
        linewidth=2,
    )
    ax.scatter(
        x_coords[1:],
        y_coords[1:],
        c="blue",
        s=200,
        label="Периферийные узлы",
        zorder=10,
        edgecolors="black",
        linewidth=1,
    )

    # Рисуем ребра с разной толщиной в зависимости от потока
    for u, v, w in edges:
        # Определяем толщину линии в зависимости от потока
        flow = edge_flows.get((u, v), 0) or edge_flows.get((v, u), 0)
        linewidth = 2 + flow * 3  # Толщина пропорциональна потоку

        # Цвет в зависимости от типа ребра
        if v == 0:
            color = "red"  # Прямые подключения к центру
        else:
            color = "blue"  # Соединения между узлами

        ax.plot(
            [points[u][0], points[v][0]],
            [points[u][1], points[v][1]],
            color=color,
            linewidth=linewidth,
            alpha=0.7,
            zorder=5,
        )

        # Подписываем стоимость ребра и поток
        mid_x = (points[u][0] + points[v][0]) / 2
        mid_y = (points[u][1] + points[v][1]) / 2

        # Смещаем подпись немного от центра ребра для читаемости
        dx = points[v][0] - points[u][0]
        dy = points[v][1] - points[u][1]
        length = math.sqrt(dx**2 + dy**2)
        if length > 0:
            offset_x = -dy * 0.1
            offset_y = dx * 0.1
        else:
            offset_x, offset_y = 0, 0

        # Информация о ребре: стоимость и поток
        edge_info = f"w={w:.1f}\nf={flow}"
        ax.text(
            mid_x + offset_x,
            mid_y + offset_y,
            edge_info,
            fontsize=9,
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor="yellow",
                alpha=0.9,
                edgecolor="gray",
            ),
            zorder=15,
            ha="center",
            va="center",
        )

    # Добавляем подписи к узлам с нагрузками
    for i, (x, y) in enumerate(points):
        if i == 0:
            label = f"{i}"
            color = "red"
        else:
            label = f"{i}\na={a[i]:.2f}"
            color = "blue"

        # Смещаем подпись от точки
        offset = 0.8
        ax.text(
            x,
            y + offset,
            label,
            fontsize=11,
            ha="center",
            va="center",
            bbox=dict(
                boxstyle="round,pad=0.4", facecolor="white", alpha=0.95, edgecolor=color
            ),
            color=color,
            fontweight="bold",
            zorder=20,
        )

    ax.set_xlabel("Координата X", fontsize=14)
    ax.set_ylabel("Координата Y", fontsize=14)
    ax.set_title(title, fontsize=16, fontweight="bold", pad=20)
    ax.set_aspect("equal")

    # Создаем кастомную легенду для потоков
    from matplotlib.lines import Line2D

    legend_elements = [
        Line2D([0], [0], color="red", lw=3, label="Прямое подключение к центру"),
        Line2D([0], [0], color="blue", lw=3, label="Соединение между узлами"),
        Line2D([0], [0], color="black", lw=1, label="Толщина линии ~ потоку"),
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            label="Центральный узел",
            markerfacecolor="red",
            markersize=10,
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="w",
            label="Периферийный узел",
            markerfacecolor="blue",
            markersize=10,
        ),
    ]
    ax.legend(handles=legend_elements, fontsize=10, loc="upper right")

    # Устанавливаем границы
    margin = 1
    ax.set_xlim(-R - margin, R + margin)
    ax.set_ylim(-R - margin, R + margin)

    plt.tight_layout()

    if filename:
        plt.savefig(filename, dpi=150, bbox_inches="tight")

    plt.show()


log.info("Строим визуализацию с потоками...")
plot_graph_with_flows(
    points,
    edges_with_constraints,
    edge_flows,
    f"Сеть с ограничениями и потоками\nОграничение d = {d}, толщина линии ~ потоку",
)

# ============================================================================
# ШАГ 8: Сравнение результатов
# ============================================================================
log.step("СРАВНЕНИЕ РЕЗУЛЬТАТОВ")

log.substep("Сводная таблица результатов")
print("\n   " + "=" * 80)
print(f"   {'ПАРАМЕТР':<40} {'БЕЗ ОГРАНИЧЕНИЙ':<20} {'С ОГРАНИЧЕНИЯМИ':<20}")
print("   " + "-" * 80)

params = [
    (
        "Суммарные затраты",
        f"{total_cost_no_constraints:.2f}",
        f"{total_cost_constraints:.2f}",
    ),
    ("Количество ребер", f"{len(mst_edges)}", f"{len(edges_with_constraints)}"),
    (
        "Прямых подключений к центру",
        f"{sum(1 for _,v,_ in mst_edges if v==0)}",
        f"{len(direct_connections)}",
    ),
    (
        "Соединений между узлами",
        f"{sum(1 for _,v,_ in mst_edges if v!=0)}",
        f"{len(peripheral_connections)}",
    ),
    (
        "Средняя длина ребра",
        f"{total_cost_no_constraints/len(mst_edges):.2f}",
        f"{total_cost_constraints/len(edges_with_constraints):.2f}",
    ),
    (
        "Максимальная длина ребра",
        f"{max(w for _,_,w in mst_edges):.2f}",
        f"{max(w for _,_,w in edges_with_constraints):.2f}",
    ),
]

for param, val1, val2 in params:
    print(f"   {param:<40} {val1:>20} {val2:>20}")

print("   " + "=" * 80)

log.substep("Анализ разницы")
cost_difference = total_cost_constraints - total_cost_no_constraints
relative_difference = (
    (cost_difference / total_cost_no_constraints) * 100
    if total_cost_no_constraints > 0
    else 0
)

log.info(f"Абсолютная разница: {cost_difference:.2f}")
log.info(f"Относительная разница: {relative_difference:.2f}%")

if cost_difference > 0:
    log.result(f"Сеть с ограничениями дороже на {relative_difference:.2f}%")
    log.info("Возможные причины:")
    log.info(
        f"1. Ограничение d={d} запрещает объединять узлы с суммарной нагрузкой > {d}"
    )
    log.info("2. Некоторые выгодные замены не могут быть применены из-за ограничений")
    log.info("3. Приходится использовать более длинные прямые подключения к центру")
else:
    log.result(f"Сеть с ограничениями дешевле на {abs(relative_difference):.2f}%")
    log.info("Причины:")
    log.info("1. Алгоритм Ежи-Вильямса эффективно объединяет близкие узлы")
    log.info("2. Экономия на устранении дублирования подключений к центру")
    log.info("3. Ограничение стимулирует поиск более эффективных конфигураций")

log.substep("Проверка выполнения ограничений")
all_constraints_satisfied = True
violations = []

# Проверяем все ребра
for u, v, w in edges_with_constraints:
    flow = edge_flows.get((u, v), 0) or edge_flows.get((v, u), 0)
    if flow > d + 1e-10:  # небольшой допуск для погрешности вычислений
        violations.append(f"Ребро ({u}, {v}): поток {flow:.4f} > d = {d}")
        all_constraints_satisfied = False

if all_constraints_satisfied:
    log.result("✓ Все ограничения выполнены! (все потоки ≤ d)")
else:
    log.warning("✗ Обнаружены нарушения ограничений:")
    for violation in violations:
        log.warning(f"   {violation}")

log.substep("Проверка связности сети")
all_nodes = set(range(len(points)))
connected_nodes = set()
for u, v, _ in edges_with_constraints:
    connected_nodes.add(u)
    connected_nodes.add(v)

if all_nodes == connected_nodes:
    log.result("✓ Сеть связна - все узлы подключены!")
else:
    missing_nodes = all_nodes - connected_nodes
    log.warning(f"✗ Сеть не связна! Не подключены узлы: {missing_nodes}")

# ============================================================================
# ШАГ 9: Детальный анализ нагрузок и соединений
# ============================================================================
log.step("ДЕТАЛЬНЫЙ АНАЛИЗ НАГРУЗОК И СОЕДИНЕНИЙ")

log.substep("Статистика нагрузок и соединений")
print("\n   " + "=" * 100)
print(
    f"   {'УЗЕЛ':<6} {'КООРДИНАТЫ':<12} {'НАГРУЗКА':<10} {'СОЕДИНЕНИЯ':<25} {'ПОТОК':<10} {'СТАТУС':<20}"
)
print("   " + "-" * 100)

for i in range(len(points)):
    if i == 0:
        coords = f"({points[i][0]}, {points[i][1]})"
        load = "Центр"
        connections = "Все"
        flow = "-"
        status = "✓"
        print(
            f"   {i:<6} {coords:<12} {load:<10} {connections:<25} {flow:<10} {status:<20}"
        )
    else:
        coords = f"({points[i][0]}, {points[i][1]})"
        load = f"{a[i]:.4f}"

        # Находим все соединения узла
        node_connections = []
        for u, v, w in edges_with_constraints:
            if u == i:
                if v == 0:
                    node_connections.append(f"→0({w:.1f})")
                else:
                    node_connections.append(f"→{v}({w:.1f})")
            elif v == i:
                node_connections.append(f"←{u}({w:.1f})")

        connections = ", ".join(node_connections) if node_connections else "Нет"

        # Находим поток от узла
        flow = "0.0"
        for (u, v), f in edge_flows.items():
            if u == i:
                flow = f"{f:.4f}"
                break

        # Проверяем ограничения
        status = "✓"
        for (u, v), f in edge_flows.items():
            if u == i or v == i:
                if f > d + 1e-10:
                    status = f"✗ {f:.4f} > {d}"
                    break

        print(
            f"   {i:<6} {coords:<12} {load:<10} {connections:<25} {flow:<10} {status:<20}"
        )

print("   " + "=" * 100)

log.substep("Анализ эффективности алгоритма Ежи-Вильямса")
log.info(f"Начальная стоимость (все к центру): {initial_cost:.2f}")
log.info(f"Конечная стоимость (с ограничениями): {total_cost_constraints:.2f}")
log.info(f"Экономия алгоритма: {initial_cost - total_cost_constraints:.2f}")
log.info(
    f"Эффективность экономии: {(initial_cost - total_cost_constraints)/initial_cost*100:.1f}%"
)

if replacements_applied > 0:
    avg_savings_per_replacement = total_savings / replacements_applied
    log.info(f"Средняя экономия на одну замену: {avg_savings_per_replacement:.2f}")
else:
    log.info("Не было применено ни одной замены")

log.substep("Рекомендации по оптимизации")
log.info("Для дальнейшего снижения затрат можно рассмотреть:")
log.info("1. Изменение ограничения d (увеличение, если допустимо)")
log.info("2. Ребалансировку нагрузок между узлами")
log.info("3. Использование других алгоритмов (Прима с ограничениями)")
log.info("4. Оптимизацию размещения узлов с учетом ограничений")

# ============================================================================
# ЗАКЛЮЧЕНИЕ
# ============================================================================
print("\n" + "=" * 100)
print("ЗАКЛЮЧЕНИЕ И ИТОГИ")
print("=" * 100)

print(f"\nИсходные данные:")
print(f"- Количество узлов: {len(points)} (1 центральный + {n} периферийных)")
print(f"- Координаты: целые числа в круге радиусом R={R}")
print(f"- Ограничение по нагрузке: d={d}")

print(f"\nРезультаты алгоритма Краскала (без ограничений):")
print(f"- Суммарная стоимость: {total_cost_no_constraints:.2f}")
print(f"- Количество рёбер: {len(mst_edges)}")
print(f"- Средняя длина ребра: {total_cost_no_constraints/len(mst_edges):.2f}")

print(f"\nРезультаты алгоритма Ежи-Вильямса (с ограничениями):")
print(f"- Суммарная стоимость: {total_cost_constraints:.2f}")
print(f"- Количество рёбер: {len(edges_with_constraints)}")
print(f"- Применено замен: {replacements_applied}")
print(
    f"- Экономия относительно начальной конфигурации: {initial_cost - total_cost_constraints:.2f}"
)

print(f"\nСравнение:")
print(f"- Разница в стоимости: {abs(cost_difference):.2f}")
print(f"- Относительная разница: {abs(relative_difference):.2f}%")

if cost_difference > 0:
    print(
        f"\nВывод: Ограничения увеличивают стоимость сети на {relative_difference:.2f}%."
    )
    print(
        "       Это плата за выполнение требований по максимальной нагрузке на соединение."
    )
else:
    print(
        f"\nВывод: Алгоритм Ежи-Вильямса позволил снизить стоимость на {abs(relative_difference):.2f}%"
    )
    print("       при выполнении всех ограничений по нагрузке.")

print(f"\nПроверка корректности:")
print(f"- Все ограничения выполнены: {'✓' if all_constraints_satisfied else '✗'}")
print(f"- Сеть связна: {'✓' if all_nodes == connected_nodes else '✗'}")
print(
    f"- Правильное количество рёбер: {'✓' if len(edges_with_constraints) >= len(points)-1 else '✗'}"
)

print("\n" + "=" * 100)
print("РЕШЕНИЕ ЗАДАЧИ ЗАВЕРШЕНО")
print("=" * 100)
