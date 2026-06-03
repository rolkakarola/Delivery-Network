import itertools
from algorithms.utils import route_cost, format_result, timer_start, timer_end


def brute_force(locations, matrix, start_node=0, return_to_start=True):
    start_time = timer_start()

    n = len(locations)
    nodes = [i for i in range(n) if i != start_node]

    best_route = None
    best_cost = float("inf")

    for perm in itertools.permutations(nodes):
        route = [start_node] + list(perm)
        if return_to_start:
            route.append(start_node)

        cost = route_cost(route, matrix)
        if cost < best_cost:
            best_cost = cost
            best_route = route

    execution_time = timer_end(start_time)
    return format_result(best_route, locations, matrix, execution_time)