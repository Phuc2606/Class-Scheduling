from typing import Dict, List


def validate_schedule(assign: Dict[int, dict], data) -> Dict:
    """Validate schedule against all constraints. Returns report dict."""
    rooms = {r.id: r for r in data['rooms']}
    sections = {s.id: s for s in data['sections']}

    report = {
        'valid': True,
        'violations': {
            'same_or_adjacent_day': [],
            'same_timeslot_within_section': [],
            'reg_size_mismatch': [],
            'prof_double_book': [],
            'prof_overload': [],
            'room_double_book': [],
            'invalid_room_or_section': [],
        },
    }

    prof_times = {}
    room_times = {}
    prof_count = {}

    for sid, entry in assign.items():
        if sid not in sections:
            report['valid'] = False
            report['violations']['invalid_room_or_section'].append(f'Section {sid} missing')
            continue
        sec = sections[sid]
        prof = entry['prof']
        prof_count[prof] = prof_count.get(prof, 0) + 1
        s1, s2 = entry['sessions']

        # check room existence
        for (d, slot, room_id) in (s1, s2):
            if room_id not in rooms:
                report['valid'] = False
                report['violations']['invalid_room_or_section'].append(f'Section {sid} uses invalid room {room_id}')

        # same/adjacent day
        if s1[0] == s2[0] or abs(s1[0] - s2[0]) == 1:
            report['valid'] = False
            report['violations']['same_or_adjacent_day'].append(sid)

        # same timeslot within section
        if s1[0] == s2[0] and s1[1] == s2[1]:
            report['valid'] = False
            report['violations']['same_timeslot_within_section'].append(sid)

        # reg_size check
        if sec.reg_size == 1:
            r1 = rooms.get(s1[2])
            r2 = rooms.get(s2[2])
            if (r1 is None) or (r2 is None) or (r1.size == 0) or (r2.size == 0):
                report['valid'] = False
                report['violations']['reg_size_mismatch'].append(sid)

        # encode times
        t1 = (s1[0], s1[1])
        t2 = (s2[0], s2[1])
        prof_times.setdefault((prof, t1), []).append(sid)
        prof_times.setdefault((prof, t2), []).append(sid)
        room_times.setdefault((s1[2], t1), []).append(sid)
        room_times.setdefault((s2[2], t2), []).append(sid)

    # post checks
    for (prof, t), sids in prof_times.items():
        if len(sids) > 1:
            report['valid'] = False
            report['violations']['prof_double_book'].append({'prof': prof, 'timeslot': t, 'sections': sids})

    for (room, t), sids in room_times.items():
        if len(sids) > 1:
            report['valid'] = False
            report['violations']['room_double_book'].append({'room': room, 'timeslot': t, 'sections': sids})

    for prof, cnt in prof_count.items():
        if cnt > 3:
            report['valid'] = False
            report['violations']['prof_overload'].append({'prof': prof, 'count': cnt})

    return report

