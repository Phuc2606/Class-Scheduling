import random
import copy
from typing import List


def tournament_selection(population: List[List[dict]], fitnesses: List[float], k: int = 3):
    selected = []
    n = len(population)
    for _ in range(n):
        aspirants = random.sample(range(n), k)
        best = max(aspirants, key=lambda i: fitnesses[i])
        selected.append(copy.deepcopy(population[best]))
    return selected
