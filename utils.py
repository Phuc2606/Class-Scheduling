from typing import Tuple


def timeslot_to_day_slot(timeslot: int, timeslots_per_day: int) -> Tuple[int, int]:
    day = timeslot // timeslots_per_day
    slot = timeslot % timeslots_per_day
    return day, slot


def day_slot_to_timeslot(day: int, slot: int, timeslots_per_day: int) -> int:
    return day * timeslots_per_day + slot


def pretty_assignment(assign):
    # assign: dict mapping section_id -> {prof, [(day,slot,room),(day,slot,room)]}
    lines = []
    for sid, v in assign.items():
        prof = v['prof']
        s1 = v['sessions'][0]
        s2 = v['sessions'][1]
        lines.append(f"Section {sid}: Prof {prof} | {s1} & {s2}")
    return "\n".join(lines)
