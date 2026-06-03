import math
import time


def haversine_distance(lat1, lng1, lat2, lng2):
    """
    Returns geographic distance in kilometers.
    """
    R = 6371.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c


def build_distance_matrix(locations):
    n = len(locations)
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i][j] = haversine_distance(
                    locations[i]["lat"],
                    locations[i]["lng"],
                    locations[j]["lat"],
                    locations[j]["lng"],
                )

    return matrix


def route_cost(route, matrix):
    total = 0.0
    for i in range(len(route) - 1):
        total += matrix[route[i]][route[i + 1]]
    return total


def route_to_coordinates(route, locations):
    coords = []
    for node_id in route:
        loc = locations[node_id]
        coords.append([loc["lat"], loc["lng"]])
    return coords


def format_result(route, locations, matrix, execution_time):
    return {
        "route_ids": route,
        "route_names": [locations[i]["name"] for i in route],
        "coordinates": route_to_coordinates(route, locations),
        "total_distance_km": round(route_cost(route, matrix), 3),
        "execution_time_s": round(execution_time, 6),
    }


def timer_start():
    return time.perf_counter()


def timer_end(start_time):
    return time.perf_counter() - start_time