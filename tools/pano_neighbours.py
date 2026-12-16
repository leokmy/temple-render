#!/usr/bin/env python3
"""pano_neighbours.py – מחשב מחדש את שדות השכנים (yaw/pitch/u/v/distance) בתחנה שזזה, בשני הכיוונים.

שומר על רשימת השכנים הקיימת (מי שכן של מי); מעדכן רק את המספרים, לפי loc/eye_z/yaw_deg שבקובץ.
שימוש: python3 tools/pano_neighbours.py TP04 [TP05 ...]   (כותב את player/tour/pano_stations.json)
הנוסחה תואמת את הקיים: yaw = כיוון מצפן (0 צפון, 90 מזרח), u = 0.5 + yaw_rel/360, v = 0.5 − pitch/180.
"""
import json, math, os, sys

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'player', 'tour', 'pano_stations.json')


def calc(a, b):
    dx, dy = b['loc'][0] - a['loc'][0], b['loc'][1] - a['loc'][1]
    dz = b.get('eye_z', b['loc'][2]) - a.get('eye_z', a['loc'][2])
    h = math.hypot(dx, dy)
    yaw = math.degrees(math.atan2(dx, dy)) % 360
    rel = (yaw - a['yaw_deg'] + 180) % 360 - 180
    pitch = math.degrees(math.atan2(dz, h))
    return {'id': b['id'], 'distance': round(math.sqrt(h * h + dz * dz), 1), 'yaw_deg': round(yaw, 1),
            'yaw_rel_deg': round(rel, 1), 'pitch_deg': round(pitch, 1),
            'u': round(0.5 + rel / 360, 4), 'v': round(0.5 - pitch / 180, 4)}


def main(ids):
    d = json.load(open(P, encoding='utf-8'))
    by = {s['id']: s for s in d['stations']}
    for i in ids:
        s = by[i]
        s['yaw_deg'] = round(math.degrees(math.atan2(s['target'][0] - s['loc'][0], s['target'][1] - s['loc'][1])) % 360, 1)
        for k, n in enumerate(s.get('neighbours') or []):
            s['neighbours'][k] = {**n, **calc(s, by[n['id']])}
            o = by[n['id']]
            for m, bn in enumerate(o.get('neighbours') or []):
                if bn['id'] == i:
                    o['neighbours'][m] = {**bn, **calc(o, s)}
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
