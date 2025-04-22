import heapq


def calc_all(packet, connections, matrix):
    graph = {}
    for con in connections:
        if con[0][0] in graph.items():
            graph[con[0][0]][con[0][1]] = con[1]
        else:
            graph[con[0][0]] = {}
            graph[con[0][0]][con[0][1]] = con[1]

        if con[0][1] in graph.items():
            graph[con[0][1]][con[0][0]] = con[1]
        else:
            graph[con[0][1]] = {}
            graph[con[0][1]][con[0][0]] = con[1]

    kl = 0
    kk = 0
    already = []
    price = 0
    for key, value in matrix.items():
        for k, v in value.items():
            if ([key, k] not in already) and ([k, key] not in already):
                distance, path = dijkstra(graph, key, k)
                already.append([key, k])
                print(distance, path)
            for i in range(len(path) - 1):
                s = sorted([path[i], path[i + 1]])
                for con in connections:
                    if s in con:
                        con[3] = v
                        con[4] = packet / (int(con[1]) - int(con[3]))
                        kl += 1
                        kk += con[4]
                        price += con[2]

    avg = round(kk / kl, 3)
    return avg, price


def dijkstra(graph, start, target):
    # Инициализация расстояний и предшественников
    distances = {vertex: float("infinity") for vertex in graph}
    distances[start] = 0
    predecessors = {
        vertex: None for vertex in graph
    }  # Словарь для хранения предшественников
    priority_queue = [(0, start)]

    while priority_queue:
        current_distance, current_vertex = heapq.heappop(priority_queue)

        # Если достигли целевой вершины, можно завершить
        if current_vertex == target:
            break

        if current_distance > distances[current_vertex]:
            continue

        for neighbor, weight in graph[current_vertex].items():
            distance = current_distance + weight

            if distance < distances[neighbor]:
                distances[neighbor] = distance
                predecessors[neighbor] = current_vertex  # Обновляем предшественника
                heapq.heappush(priority_queue, (distance, neighbor))

    # Восстанавливаем путь до целевой вершины
    path = []
    current_vertex = target
    while current_vertex is not None:
        path.append(current_vertex)
        current_vertex = predecessors[current_vertex]
    path.reverse()  # Возвращаем путь в правильном порядке

    return distances[target], path
