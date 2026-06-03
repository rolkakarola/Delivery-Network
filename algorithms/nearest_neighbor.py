from algorithms.utils import format_result, timer_start, timer_end


def nearest_neighbor(locations, matrix, start_node=0, return_to_start=True):
    start_time = timer_start()

    n = len(locations)
    unvisited = set(range(n))
    unvisited.remove(start_node)

    route = [start_node]
    current = start_node

    while unvisited:
        next_node = min(unvisited, key=lambda node: matrix[current][node])
        route.append(next_node)
        unvisited.remove(next_node)
        current = next_node

    if return_to_start:
        route.append(start_node)

    execution_time = timer_end(start_time)
    return format_result(route, locations, matrix, execution_time)