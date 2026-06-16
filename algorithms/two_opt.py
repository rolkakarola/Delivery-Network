from algorithms.utils import format_result, route_cost, timer_start, timer_end


def two_opt(locations, matrix, start_node=0):
    start_time = timer_start()
    n = len(locations)

    # Start from nearest-neighbor solution as initial route
    unvisited = set(range(n))
    unvisited.remove(start_node)
    route = [start_node]
    current = start_node
    while unvisited:
        nearest = min(unvisited, key=lambda node: matrix[current][node])
        route.append(nearest)
        unvisited.remove(nearest)
        current = nearest
    route.append(start_node)

    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                # Reverse the segment between i and j
                new_route = route[:i] + route[i:j + 1][::-1] + route[j + 1:]
                if route_cost(new_route, matrix) < route_cost(route, matrix):
                    route = new_route
                    improved = True

    execution_time = timer_end(start_time)
    return format_result(route, locations, matrix, execution_time)
