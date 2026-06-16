import math


def held_karp(matrix, start_node=0, locations=None):
    n = len(matrix)
    INF = math.inf

    # dp[mask][last] = (min_cost, previous_node)
    dp = [[None] * n for _ in range(1 << n)]

    # Initialize: direct edges from start_node to every other node
    for i in range(n):
        if i == start_node:
            continue
        mask = (1 << start_node) | (1 << i)
        dp[mask][i] = (matrix[start_node][i], start_node)

    # Fill DP — iterate over all masks in ascending order
    for mask in range(1 << n):
        if not (mask & (1 << start_node)):
            continue  # every valid path must include start_node
        for last in range(n):
            if dp[mask][last] is None:
                continue
            if not (mask & (1 << last)):
                continue
            cost = dp[mask][last][0]

            for next_node in range(n):
                if mask & (1 << next_node):
                    continue
                new_mask = mask | (1 << next_node)
                new_cost = cost + matrix[last][next_node]
                if dp[new_mask][next_node] is None or new_cost < dp[new_mask][next_node][0]:
                    dp[new_mask][next_node] = (new_cost, last)

    # Find the best node to close the cycle back to start_node
    full_mask = (1 << n) - 1
    best_cost = INF
    best_last = None

    for last in range(n):
        if last == start_node or dp[full_mask][last] is None:
            continue
        total = dp[full_mask][last][0] + matrix[last][start_node]
        if total < best_cost:
            best_cost = total
            best_last = last

    # Reconstruct path by backtracking through dp
    path = []
    mask = full_mask
    last = best_last

    while last != start_node:
        path.append(last)
        _, prev = dp[mask][last]
        mask = mask ^ (1 << last)
        last = prev

    path = [start_node] + list(reversed(path)) + [start_node]

    # Build route_names and coordinates if locations provided
    route_names = []
    coordinates = []
    if locations:
        route_names = [locations[i]["name"] for i in path]
        coordinates = [[locations[i]["lat"], locations[i]["lng"]] for i in path]

    return {
        "route_ids": path,
        "route_names": route_names,
        "coordinates": coordinates,
        "total_distance_km": round(best_cost, 3),
        "execution_time_s": None,
    }