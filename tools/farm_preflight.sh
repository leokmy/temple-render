#!/usr/bin/env bash
# farm_preflight.sh – T-329 (סוכן א, לילה יב): שלוש הבדיקות שלפני כל שיגור לחוות הרינדור, בפקודה אחת.
# שימוש:  bash tools/farm_preflight.sh shots/<רשימה>.json [work/model.blend]
#   1. measure_guard – המידות ההלכתיות במודל (חובה; כשל = עצירה)
#   2. shot_audit – כל שוט ברשימה (BAD = עצירה, חוץ מאזעקת השווא הידועה של סעיף 13 – מצלמה בתוך קופסת לשכה; מסומן בשוט "interior": true)
#   3. direction_check --shots – מצפן הכיוונים (FAIL = עצירה); שוט חדש צריך שדה "station" (מזהה תחנה מ-data/avoda_path.json) או שם מזהה
#   4. clock_check --shots – בודק השעון (T-353, לילה יד): אור השוט מול שעת התחנה (C1–C4); FAIL = עצירה, WARN מודפס
#   5. tamid_continuity – רצף "תמיד של שחר" (T-408/T-426, לילה יט): מידע בלבד, אינו מעכב את השיגור (גם FAIL שלו
#      רק מודפס – סדר העבודה נבדק בשורות התכנית, לא בשוטים); דוח ב-work/preflight/tamid/tamid_continuity.md
#   6. rambam_order --strict (T-446, לילה כא): כשברשימה יש שוטי TF_ – סדר הרמב"ם (תמידין ומוספין ג,טז; ו,א–ט) בחמשת
#      המקורות (avoda_path, התכנית, שעון האנימטיק, הקריינות, הקול) – הפרה = עצירה. רשימה בלי שוטי TF – מידע בלבד.
# יציאה 0 – אפשר לדחוף ולשגר (gh api ... dispatches, ראה README).
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SHOTS="${1:?רשימת שוטים}"; BLEND="${2:-$REPO/work/model.blend}"; OUT="$REPO/work/preflight"; mkdir -p "$OUT"
rc=0
python3 -I "$REPO/tools/measure_guard.py" "$BLEND" > "$OUT/measure_guard.log" 2>&1 || { echo "measure_guard: FAIL"; grep ^FAIL "$OUT/measure_guard.log"; rc=1; }
echo "measure_guard: $(grep -c ^PASS "$OUT/measure_guard.log") PASS"
python3 -I "$REPO/tools/shot_audit.py" --blend "$BLEND" --shots "$SHOTS" --out "$OUT/audit" > "$OUT/shot_audit.log" 2>&1
python3 - "$SHOTS" "$OUT/shot_audit.log" <<'EOF' || rc=1
import json, re, sys
shots = {s['name']: s for s in json.load(open(sys.argv[1], encoding='utf-8')) if isinstance(s, dict) and 'name' in s}
bad = 0
for l in open(sys.argv[2], encoding='utf-8'):
    m = re.match(r'^BAD\s+(\S+)\s+(.*)', l)
    if not m: continue
    if shots.get(m.group(1), {}).get('interior') and 'גוף מוצק' in m.group(2):
        print('shot_audit: INFO', m.group(1), '– סעיף 13, מצלמה בתוך לשכה (interior) – אזעקת שווא ידועה'); continue
    print('shot_audit: BAD', m.group(1), m.group(2).strip()); bad += 1
nost = [n for n, s in shots.items() if 'station' not in s and 'marker' not in s]
if nost: print('הערה: %d שוטים בלי שדה station (T-329):' % len(nost), ', '.join(nost[:8]))
sys.exit(1 if bad else 0)
EOF
python3 -I "$REPO/tools/direction_check.py" --shots "$SHOTS" > "$OUT/direction_check.log" 2>&1
grep -E "^FAIL שוטים" "$OUT/direction_check.log" && rc=1
echo "direction_check: $(grep -E '^FAIL:' "$OUT/direction_check.log")"
python3 -I "$REPO/tools/clock_check.py" --shots "$SHOTS" --out "$OUT/clock" > "$OUT/clock_check.log" 2>&1; crc=$?
grep -E "^(FAIL|WARN) " "$OUT/clock_check.log" | head -20
[ $crc != 0 ] && { echo "clock_check: FAIL (C1–C4) – ראה $OUT/clock/report.txt"; rc=1; } || echo "clock_check: PASS"
python3 -I "$REPO/tools/tamid_continuity.py" --out "$OUT/tamid" > "$OUT/tamid_continuity.log" 2>&1; trc=$?
echo "tamid_continuity (לא מעכב): $(head -1 "$OUT/tamid_continuity.log")"
grep -E "^FAIL " "$OUT/tamid_continuity.log" | head -5
[ $trc != 0 ] && echo "tamid_continuity: יש FAIL – לבדוק לפני הרכבת הסרט (ראה $OUT/tamid/tamid_continuity.md)"
if python3 -c "import json,sys; sys.exit(0 if any(isinstance(s,dict) and str(s.get('name','')).startswith('TF_') for s in json.load(open(sys.argv[1],encoding='utf-8'))) else 1)" "$SHOTS" 2>/dev/null; then
  python3 -I "$REPO/tools/rambam_order.py" --strict --out "$OUT/rambam" > "$OUT/rambam_order.log" 2>&1 \
    && echo "rambam_order: $(head -1 "$OUT/rambam_order.log")" \
    || { echo "rambam_order: FAIL (שוטי TF – מעכב, T-446)"; grep -E "הפרה|FAIL" "$OUT/rambam_order.log" | head -8; rc=1; }
else
  python3 -I "$REPO/tools/rambam_order.py" --out "$OUT/rambam" > "$OUT/rambam_order.log" 2>&1; echo "rambam_order (אין שוטי TF – לא מעכב): $(head -1 "$OUT/rambam_order.log")"
fi
[ $rc = 0 ] && echo "PREFLIGHT PASS – אפשר לשגר" || echo "PREFLIGHT FAIL – לא לשגר"
exit $rc
