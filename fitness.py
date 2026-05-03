from typing import List
from utils import day_slot_to_timeslot


def fitness_func(individual: List[dict], data) -> float:
    """Fitness: enforce hard constraints; among feasible schedules prefer balanced professor loads.

    Returns float in (0,1]; 0 means infeasible (violates hard constraints).
    """

    rooms = data['rooms']
    sections = data['sections']
    timeslots_per_day = data['meta']['timeslots_per_day']

    room_map = {r.id: r for r in rooms}

    prof_times = {}
    room_times = {}
    prof_course_count = {}
    penalty = 0.0

    # 1) gene-level constraints (soft for day/room, hard for missing room)
    for sid_idx, gene in enumerate(individual):
        sec = sections[sid_idx]
        prof = gene['prof']
        prof_course_count[prof] = prof_course_count.get(prof, 0) + 1

        s1, s2 = gene['sessions']
        # a) sessions on same or adjacent days -> soft penalty
        # penalty: same day 50, adjacent 30
        if s1[0] == s2[0]:
            penalty = penalty + 50
        elif abs(s1[0] - s2[0]) == 1:
            penalty = penalty + 30

        # b) sessions cannot be same timeslot (hard)
        if s1[0] == s2[0] and s1[1] == s2[1]:
            return 0.0

        # c) room size compatibility: small room (0) cannot host reg_size 1 (hard)
        r1 = room_map.get(s1[2])
        r2 = room_map.get(s2[2])
        if r1 is None or r2 is None:
            return 0.0
        if sec.reg_size == 1 and (r1.size == 0 or r2.size == 0):
            return 0.0

        # encode times
        t1 = day_slot_to_timeslot(s1[0], s1[1], timeslots_per_day)
        t2 = day_slot_to_timeslot(s2[0], s2[1], timeslots_per_day)

        prof_times[(prof, t1)] = prof_times.get((prof, t1), 0) + 1
        prof_times[(prof, t2)] = prof_times.get((prof, t2), 0) + 1
        room_times[(s1[2], t1)] = room_times.get((s1[2], t1), 0) + 1
        room_times[(s2[2], t2)] = room_times.get((s2[2], t2), 0) + 1

    # 2) aggregate hard constraints
    # professor cannot teach two courses at same timeslot
    for _, v in prof_times.items():
        if v > 1:
            return 0.0

    # room cannot host two sections at same timeslot
    for _, v in room_times.items():
        if v > 1:
            return 0.0

    # professor cannot teach >3 sections (hard)
    for _, cnt in prof_course_count.items():
        if cnt > 3:
            return 0.0

    # If reached here, schedule is feasible. Compute a secondary score to encourage balanced loads.
    loads = list(prof_course_count.values())
    if not loads:
        return 1.0
    mean = sum(loads) / len(loads)
    # compute normalized inverse of stddev: higher is better
    import math

    variance = sum((x - mean) ** 2 for x in loads) / len(loads)
    std = math.sqrt(variance)
    # map std in [0, ...] to score in (0,1]: smaller std -> closer to 1
    sec_score = 1.0 / (1.0 + std)

    # final fitness: incorporate penalty (soft violations) and secondary score
    # map penalty -> (0,1] via 1/(1+penalty)
    base = 1.0 / (1.0 + penalty)
    # combine with sec_score: weight base (0.7) and sec_score (0.3)
    fitness = 0.7 * base + 0.3 * sec_score
    return fitness
