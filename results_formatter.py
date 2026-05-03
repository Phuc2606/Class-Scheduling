from typing import Dict

DAY_NAMES = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']


def write_readable_schedule(assign: Dict[int, dict], data, out='results/final_schedule_readable.txt'):
    rooms = {r.id: r for r in data['rooms']}
    courses = {c.id: c for c in data['courses']}
    sections = {s.id: s for s in data['sections']}

    lines = []
    lines.append('Final Schedule (readable)')
    for sid in sorted(assign.keys()):
        entry = assign[sid]
        prof = entry['prof']
        sess = entry['sessions']
        s_lines = [f"Section {sid}  Course:{courses[sections[sid].course_id].name}  Prof:{prof}"]
        for i, (d, slot, room_id) in enumerate(sess, start=1):
            room = rooms.get(room_id)
            room_size = 'Large' if room and room.size == 1 else 'Small'
            day = DAY_NAMES[d] if d < len(DAY_NAMES) else f'Day{d}'
            s_lines.append(f"  Session {i}: {day} slot-{slot+1}, Room {room_id} ({room_size})")
        lines.append('\n'.join(s_lines))

    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(lines))

    print(f"Saved readable schedule to {out}")
