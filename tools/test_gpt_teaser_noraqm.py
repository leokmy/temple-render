#!/usr/bin/env python3
# בדיקות ל-T-1139 (הממציא, תחנה 3, 12.12.2026): כותרות gpt_teaser_live בלי libraqm (Pillow ב-Windows).
# הרצה: python3 -I tools/test_gpt_teaser_noraqm.py      בלי ffmpeg / scipy / bpy.
# הגופן: $WORK/fonts/vilna-medium.ttf (BA Vilna – מחוץ למאגר). אם איננו – גופן עברי של המערכת, לבדיקת המנגנון בלבד.
# טכני – אין מקור הלכתי. הכלל שנשמר: כותרות BA Vilna, ריווח 0.2 (כללי הפרויקט).
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont, features
import gpt_teaser_live as G

OK = FAIL = 0


def case(name, got, want=True):
    global OK, FAIL
    if got == want: OK += 1; print('PASS', name)
    else: FAIL += 1; print('FAIL', name, 'got', got, 'want', want)


def find_font():
    cands = []
    if os.environ.get('WORK'): cands.append(os.path.join(os.environ['WORK'], 'fonts', 'vilna-medium.ttf'))
    cands += [os.path.join(os.path.dirname(G.HERE), 'work', 'fonts', 'vilna-medium.ttf'),
              'C:/Windows/Fonts/david.ttf', 'C:/Windows/Fonts/arial.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/freefont/FreeSerif.ttf']
    for p in cands:
        if os.path.exists(p): return p
    return None


class Rec:
    """ImageDraw מזויף: רושם כל קריאה, ונכשל אם הועבר direction / features בלי raqm (כמו Pillow האמיתי)."""
    def __init__(self, adv=10.0): self.calls = []; self.adv = adv; self.bad = 0

    def _chk(self, kw):
        if not G.RAQM and (kw.get('direction') or kw.get('features') or kw.get('language')): self.bad += 1; raise KeyError('raqm')

    def textlength(self, s, font=None, **kw):
        self._chk(kw); return self.adv * sum(1 for ch in s if not G._MARK.match(ch))

    def text(self, xy, s, font=None, fill=None, **kw):
        self._chk(kw); self.calls.append((xy[0], xy[1], s))


class F:
    size = 40


REAL_RAQM = bool(features.check('raqm'))
case('RAQM במודול משקף את Pillow', G.RAQM, REAL_RAQM)

# ---------- המנגנון, בלי raqm (מאולץ) ----------
G.RAQM = False
case('_kw בלי raqm – ריק (אין direction ואין features)', (G._kw(), G._kw(True)), ({}, {}))
d = Rec(); f = F(); trk = 0.2 * f.size
end = G._track(d, 'שלום', f, 1000, 50, (1, 2, 3, 255))
xs = [c[0] for c in d.calls]
case('עברית: אות-אות, בסדר הקריאה', [c[2] for c in d.calls], ['ש', 'ל', 'ו', 'ם'])
case('עברית: האות הראשונה היא הימנית, וכל אות משמאל לקודמתה', xs == sorted(xs, reverse=True) and xs[0] == 990.0)
case('ריווח 0.2 מגודל הגופן בין אות לאות', [round(a - b, 6) for a, b in zip(xs, xs[1:])], [10 + trk] * 3)
case('_track מחזיר את הקצה השמאלי (פחות ריווח אחד)', round(end, 6), round(1000 - 4 * 10 - 4 * trk, 6))
case('_width = סכום האותיות + ריווח ביניהן', round(G._width(d, 'שלום', f), 6), round(4 * 10 + 3 * trk, 6))
case('לא הועבר direction/features ל-Pillow', d.bad, 0)

d = Rec(); G._track(d, 'סרט GPT חי', f, 1000, 0, (0, 0, 0, 255))
ltr = [(c[0], c[2]) for c in d.calls if c[2] in 'GPT']
case('רצף לטיני (GPT) מצויר משמאל לימין, לא הפוך (T-493)', [s for _x, s in sorted(ltr)], ['G', 'P', 'T'])
heb_before = [c[0] for c in d.calls if c[2] in 'סרט']; heb_after = [c[0] for c in d.calls if c[2] in 'חי']
case('הלטיני יושב בין העברית שלפניו (מימין) לעברית שאחריו (משמאל)', min(heb_before) > max(x for x, _ in ltr) and min(x for x, _ in ltr) > max(heb_after))
case('ריווח 0.2 גם בתוך הרצף הלטיני', [round(b - a, 6) for a, b in zip(sorted(x for x, _ in ltr), sorted(x for x, _ in ltr)[1:])], [10 + trk] * 2)
case('מספר עם נקודה (3.5) נשאר רצף אחד משמאל לימין', [r for r in G._runs('גובה 3.5 אמות') if r[1]], [('3.5', True)])

d = Rec(); G._track(d, 'בָּרוּךְ', f, 1000, 0, (0, 0, 0, 255))
case('ניקוד נצמד לאות שלפניו – ארבע יחידות, בלי ריווח לסימן', ([len(d.calls)], [round(a - b, 6) for a, b in zip([c[0] for c in d.calls], [c[0] for c in d.calls][1:])]), ([4], [10 + trk] * 3))
case('_width עם ניקוד = כמו בלי ניקוד', round(G._width(Rec(), 'בָּרוּךְ', f), 6), round(G._width(Rec(), 'ברוך', f), 6))

d = Rec(); sh = Rec(); G._track(d, 'אב', f, 500, 10, (0, 0, 0, 255), sh)
case('צל: אותה אות, היסט (2,2)', [(c[0] - 2, c[1] - 2, c[2]) for c in sh.calls], d.calls)

# ---------- עם raqm (מאולץ) – הקריאות כמו בקוד הישן ----------
G.RAQM = True
case('_kw עם raqm – כמו הקוד הישן', (G._kw(), G._kw(True)), ({'features': ['-kern']}, {'direction': 'rtl', 'features': ['-kern']}))
case('עם raqm: פירוק תו-תו כמו קודם (בלי הצמדת ניקוד); בלי raqm – שתי יחידות', (len(G._runs('בָּר')), len(G._heb('בָּר')) if not setattr(G, 'RAQM', False) else 0, setattr(G, 'RAQM', True)), (len('בָּר'), 2, None))
G.RAQM = False

# ---------- גופן אמיתי, Pillow אמיתי, בלי raqm ----------
fp = find_font()
if fp is None:
    print('INFO לא נמצא גופן – בדיקות הציור האמיתי דולגו')
else:
    vilna = os.path.basename(fp) == 'vilna-medium.ttf'
    print('INFO גופן: %s%s' % (os.path.basename(fp), '' if vilna else ' (לא BA Vilna – בדיקת מנגנון בלבד)'))
    tmp = tempfile.mkdtemp(prefix='t_noraqm_'); out = os.path.join(tmp, 't.png')
    try: G.title_png(fp, 'קול שער הגדול שנפתח', 'תמיד ג,ח', out); ok = True
    except Exception as e: ok = repr(e)
    case('title_png רץ בלי raqm', ok)
    im = Image.open(out); bb = im.getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
    case('הכותרת בגודל 1280×720, ויש בה ציור', (im.size, bb is not None), ((1280, 720), True))
    dd = ImageDraw.Draw(Image.new('RGBA', (8, 8))); f38 = ImageFont.truetype(fp, 38)
    wd = G._width(dd, 'קול שער הגדול שנפתח', f38)
    case('הכותרת מיושרת לימין ב-x=1206 (W-74), עד 4 פיקסלים', bb is not None and abs(bb[2] - (G.W - 74)) <= 4, True)
    case('הקצה השמאלי = ימין פחות _width (עד 6 פיקסלים)', bb is not None and abs(bb[0] - (G.W - 74 - wd)) <= 6, True)
    t = 'קול שער'
    adv = sum(dd.textlength(ch, font=f38) for ch in t)
    case('הרוחב = סכום רוחבי האותיות + 0.2·38 לכל רווח בין אותיות', round(G._width(dd, t, f38), 3), round(adv + 0.2 * 38 * (len(t) - 1), 3))
    # האות הימנית בתמונה היא האות הראשונה: מציירים "ק" לבדה באותו מקום ומשווים את העמודות הימניות
    a = Image.new('RGBA', (400, 120), (0, 0, 0, 0)); G._track(ImageDraw.Draw(a), 'קול', f38, 380, 20, (255, 255, 255, 255))
    b = Image.new('RGBA', (400, 120), (0, 0, 0, 0)); G._track(ImageDraw.Draw(b), 'ק', f38, 380, 20, (255, 255, 255, 255))
    x0 = int(380 - dd.textlength('ק', font=f38))
    case('האות הראשונה ("ק") היא הימנית ביותר – זהה לציור שלה לבדה', a.crop((x0, 0, 400, 120)).tobytes() == b.crop((x0, 0, 400, 120)).tobytes())
    try: G.end_png(fp, [('בית המקדש השני', 64), ('GPT – טיזר', 30)], os.path.join(tmp, 'e.png')); ok = True
    except Exception as e: ok = repr(e)
    case('end_png (כרטיס הסיום) רץ בלי raqm', ok)
    e = Image.open(os.path.join(tmp, 'e.png')).convert('L').point(lambda v: 255 if v > 60 else 0).getbbox()
    case('כרטיס הסיום ממורכז (עד 6 פיקסלים)', e is not None and abs((e[0] + e[2]) / 2 - G.W / 2) <= 6, True)
    if REAL_RAQM:                       # בחווה (לינוקס, יש raqm): הציור בלי raqm זהה לציור עם raqm
        G.RAQM = True; o2 = os.path.join(tmp, 'r.png'); G.title_png(fp, 'קול שער הגדול שנפתח', 'תמיד ג,ח', o2); G.RAQM = False
        from PIL import ImageChops
        diff = ImageChops.difference(Image.open(o2).convert('RGBA'), im.convert('RGBA')).getbbox()
        bb2 = Image.open(o2).getchannel('A').point(lambda v: 255 if v > 200 else 0).getbbox()
        case('עם raqm ובלי raqm – אותה תיבת כותרת (עד 2 פיקסלים)', all(abs(p - q) <= 2 for p, q in zip(bb, bb2)))
        print('INFO הפרש פיקסלים בין שני המצבים:', diff)
    else:
        print('INFO אין raqm במחשב הזה – ההשוואה לציור עם raqm לא נבדקה (תרוץ בחווה)')
    import shutil; shutil.rmtree(tmp, ignore_errors=True)

G.RAQM = REAL_RAQM
print('%d/%d' % (OK, OK + FAIL)); sys.exit(1 if FAIL else 0)
