import copy
import random
from typing import Tuple, List

def one_point_crossover(parent1: List[dict], parent2: List[dict]) -> Tuple[List[dict], List[dict]]:
    n = len(parent1)
    if n <= 1:
        return copy.deepcopy(parent1), copy.deepcopy(parent2)
    point = random.randint(1, n - 1)
    child1 = copy.deepcopy(parent1[:point] + parent2[point:])
    child2 = copy.deepcopy(parent2[:point] + parent1[point:])
    return child1, child2
