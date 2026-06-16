import random
from algorithms.utils import format_result, route_cost, timer_start, timer_end


def genetic(locations, matrix, start_node=0, population_size=None, generations=None, mutation_rate=0.02):
    n = len(locations)
    # Scale effort with problem size — small n converges fast with fewer iterations
    if population_size is None:
        population_size = max(40, min(120, n * 8))
    if generations is None:
        generations = max(80, min(400, n * 20))
    start_time = timer_start()
    n = len(locations)
    inner = [i for i in range(n) if i != start_node]

    def make_route(perm):
        return [start_node] + perm + [start_node]

    def random_individual():
        p = inner[:]
        random.shuffle(p)
        return p

    def fitness(perm):
        return route_cost(make_route(perm), matrix)

    def tournament_select(pop, k=4):
        candidates = random.sample(pop, k)
        return min(candidates, key=fitness)

    def ordered_crossover(p1, p2):
        size = len(p1)
        a, b = sorted(random.sample(range(size), 2))
        child = [None] * size
        child[a:b] = p1[a:b]
        fill = [g for g in p2 if g not in child]
        idx = 0
        for i in range(size):
            if child[i] is None:
                child[i] = fill[idx]
                idx += 1
        return child

    def mutate(perm):
        p = perm[:]
        if random.random() < mutation_rate:
            i, j = random.sample(range(len(p)), 2)
            p[i], p[j] = p[j], p[i]
        return p

    population = [random_individual() for _ in range(population_size)]
    best = min(population, key=fitness)

    for _ in range(generations):
        new_pop = [best[:]]  # elitism: carry the best individual forward
        while len(new_pop) < population_size:
            p1 = tournament_select(population)
            p2 = tournament_select(population)
            child = mutate(ordered_crossover(p1, p2))
            new_pop.append(child)
        population = new_pop
        candidate = min(population, key=fitness)
        if fitness(candidate) < fitness(best):
            best = candidate

    route = make_route(best)
    execution_time = timer_end(start_time)
    return format_result(route, locations, matrix, execution_time)
