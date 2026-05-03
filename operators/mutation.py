import random
from typing import List

def mutate(individual: List[dict], sections, rooms, timeslots_per_day, mute_prob=0.1):
    for i in range(len(individual)):
        if random.random() < mute_prob:
            if random.random() < 0.4:
                individual[i]['prof'] = random.randint(1, 10)
            if random.random() < 0.6:
                si = random.choice([0, 1])
                days = list(range(5))
                d = random.choice(days)
                valid = [dd for dd in days if abs(dd - d) >= 2]
                if not valid:
                    d2 = random.choice([dd for dd in days if dd != d])
                else:
                    d2 = random.choice(valid)
                slot = random.randrange(timeslots_per_day)
                reg_size = sections[i].reg_size
                compatible_rooms = [r for r in rooms if (r.size == 1 or reg_size == 0)]
                if not compatible_rooms:
                    room = random.choice(rooms).id
                else:
                    room = random.choice(compatible_rooms).id
                individual[i]['sessions'][si] = (d2, slot, room)
    return individual
