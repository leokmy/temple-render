# gate_open_clip.py – T-1042 (סוכן א, לילה מז): רצף פריימים מתוזמן של פתיחת שער ההיכל, מסונכרן לקול השער.
# הקלט: פריימי החווה של shots/v74_night47_a.json (tools/build_t1042_shots.py) – V74_gate_pov_in_NN (הזוג הפנימי, p 0..1),
# V74_gate_pov_gap_NN (המצלמה הולכת בעובי הפתח), V74_gate_pov_out_NN (הזוג החיצוני), או V74_gate_ulam_NN (מן האולם).
# הפלט: <out_dir>/<prefix>_%03d.jpg – פריים לכל 1/25 ש' לאורך החלון (ברירת מחדל 5.5 ש'), כך ש-build_trailer (seq) מותח אותם 1:1.
# התזמון – gate_sound.timeline(span, pairs=2) כפי שהקול מונח בטריילר: at = תחילת החלון + sfx_lead (0.2), span = clip(SD-0.55-0.2, 4.6, 7.2).
#   הזוג הפנימי נע ב-delatot ונעצר ב-boom1 (ההלם העמום); ההליכה בעובי הפתח – בפער; הזוג החיצוני נע ב-delatot2 ונעצר ב-boom.
#   בין שני פריימים מרונדרים – מיזוג ליניארי (התנועה הרציפה), בלי להזיז את רגע ההלם.
# מקור: מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז; תמיד ג,ז; data/decision_t992.md.
# שימוש: python3 tools/gate_open_clip.py --frames <dir> --out <dir> [--mode pov|ulam] [--sd 5.5] [--lead 0.2] [--prefix V74_gate_seq]
import argparse, os, sys, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate_sound

ap = argparse.ArgumentParser(); ap.add_argument('--frames'); ap.add_argument('--out'); ap.add_argument('--mode', default='pov')
ap.add_argument('--sd', type=float, default=5.5); ap.add_argument('--lead', type=float, default=0.2); ap.add_argument('--fps', type=int, default=25)
ap.add_argument('--prefix', default=None)
A = ap.parse_args()
pre = A.prefix or ('V74_gate_seq' if A.mode == 'pov' else 'V74_gate_useq')
lo, hi = gate_sound.SPAN_RANGE[2]
span = float(np.clip(A.sd - 0.55 - A.lead, lo, hi)); T = gate_sound.timeline(span, 2)
sh = lambda v: v + A.lead
in0, in1 = sh(T['delatot'][0]), sh(T['boom1']); out0, out1 = sh(T['delatot2'][0]), sh(T['boom'])

def seq(prefix):
    fs = sorted(f for f in os.listdir(A.frames) if f.startswith(prefix) and f.endswith('.jpg') and f[len(prefix):-4].isdigit())
    return [os.path.join(A.frames, f) for f in fs]
if A.mode == 'pov':
    IN, GAP, OUT = seq('V74_gate_pov_in_'), seq('V74_gate_pov_gap_'), seq('V74_gate_pov_out_')
    track = [(in0, in1, IN), (in1, out0, [IN[-1]] + GAP), (out0, out1, [GAP[-1] if GAP else IN[-1]] + OUT)]
    first = IN[0]
else:
    U = seq('V74_gate_ulam_'); track = [(out0, out1, U)]; first = U[0]
if not all(t[2] for t in track): raise SystemExit('חסרים פריימים: %s' % [len(t[2]) for t in track])
cache = {}
def img(p):
    if p not in cache: cache[p] = np.asarray(Image.open(p).convert('RGB'), np.float32)
    return cache[p]
def frame_at(t):
    cur = first
    for a, b, fs in track:
        if t < a: break
        if t >= b: cur = fs[-1]; continue
        u = (t - a) / (b - a) * (len(fs) - 1); i = int(u); f = u - i
        if i + 1 >= len(fs): return img(fs[-1])
        return img(fs[i]) * (1 - f) + img(fs[i + 1]) * f
    return img(cur)
os.makedirs(A.out, exist_ok=True)
n = int(round(A.sd * A.fps))
for k in range(n):
    Image.fromarray(np.clip(frame_at(k / A.fps), 0, 255).astype(np.uint8)).save(os.path.join(A.out, '%s_%03d.jpg' % (pre, k)), quality=93)
rep = dict(prefix=pre, n=n, fps=A.fps, span=round(span, 3), lead=A.lead, inner=(round(in0, 3), round(in1, 3)), outer=(round(out0, 3), round(out1, 3)),
           rendered=[len(t[2]) for t in track], source='מידות ד,א–ב; רמב"ם בית הבחירה ד,ו–ז; תמיד ג,ז; data/decision_t992.md')
json.dump(rep, open(os.path.join(A.out, pre + '_timing.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps(rep, ensure_ascii=False))
