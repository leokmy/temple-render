# T-197 – כתוביות מראי מקום לנגן (player/trailer_<version>.he.vtt; הגרסה מ-player/hotspots.json): רמז אחד לכל שוט – כותרת השוט ומראה המקום,
# ובשורה השנייה לשון הכותרת שבטריילר (shots/trailer_v14_titles.json), אם יש. הכתוביות ממוקמות בראש המסך כדי לא לכסות את הכותרות הצרובות.
# הרצה: python3 -I tools/build_player_vtt.py [--titles shots/trailer_v15_titles.json]
import sys
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
H = json.load(open(os.path.join(R, 'player/hotspots.json'), encoding='utf-8'))
TT = sys.argv[sys.argv.index('--titles') + 1] if '--titles' in sys.argv else 'shots/trailer_v15_titles.json'
T = {round(r[0], 2): r[3] for r in json.load(open(os.path.join(R, TT), encoding='utf-8'))}
# חלון שלא הוחלף (45.5 – המלתראות) לקוח מן הטריילר הבסיסי v14
for r in json.load(open(os.path.join(R, 'shots/trailer_v14_titles.json'), encoding='utf-8')): T.setdefault(round(r[0], 2), r[3])
ts = lambda s: '%02d:%02d:%06.3f' % (s // 3600, (s % 3600) // 60, s % 60)
out = ['WEBVTT', '', 'NOTE נוצר ב-tools/build_player_vtt.py מתוך player/hotspots.json – מראי מקום לכל שוט בטריילר ' + H['version'], '']
for i, s in enumerate(H['shots']):
    t0 = s['t0']; t1 = H['shots'][i + 1]['t0'] if i + 1 < len(H['shots']) else t0 + 5.5
    out += ['shot-%d' % (i + 1), '%s --> %s line:6%% position:50%% align:center' % (ts(t0 + 0.2), ts(t1 - 0.1)),
            '%s · %s' % (s['title'], s['ref'])] + ([T[round(t0, 2)]] if T.get(round(t0, 2)) else []) + ['']
open(os.path.join(R, 'player/trailer_%s.he.vtt' % H['version']), 'w', encoding='utf-8').write('\n'.join(out))
print('cues', len(H['shots']))
