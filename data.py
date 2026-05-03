import random
from dataclasses import dataclass
from typing import List, Dict, Tuple


@dataclass
class Room:
    id: int
    size: int  # 0 small, 1 large


@dataclass
class Course:
    id: int
    name: str


@dataclass
class Section:
    id: int
    course_id: int
    reg_size: int  # 0 or 1


@dataclass
class Professor:
    id: int


def generate_dataset(seed: int = 1):
    random.seed(seed)
    num_courses = 15
    num_sections = 10
    num_professors = 10
    num_days = 5
    timeslots_per_day = 6
    num_rooms = 30

    courses = [Course(i + 1, f"Course-{i+1}") for i in range(num_courses)]

    # Sections: pick courses for sections (courses may repeat)
    sections: List[Section] = []
    for s in range(num_sections):
        course_id = random.randint(1, num_courses)
        reg_size = random.choice([0, 1])
        sections.append(Section(s + 1, course_id, reg_size))

    professors = [Professor(i + 1) for i in range(num_professors)]

    # Rooms with sizes: some small (0), some large (1)
    rooms = []
    for r in range(num_rooms):
        # make ~40% small, 60% large
        size = 0 if r < int(0.4 * num_rooms) else 1
        rooms.append(Room(r + 1, size))

    meta = {
        "num_days": num_days,
        "timeslots_per_day": timeslots_per_day,
        "num_timeslots": num_days * timeslots_per_day,
    }

    return {
        "courses": courses,
        "sections": sections,
        "professors": professors,
        "rooms": rooms,
        "meta": meta,
    }


if __name__ == "__main__":
    ds = generate_dataset()
    print(f"Generated {len(ds['sections'])} sections, {len(ds['rooms'])} rooms")
