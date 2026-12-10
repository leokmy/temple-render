#!/usr/bin/env bash
# post_build_check.sh – T-374 (סוכן א, לילה טז): הבדיקה שאחרי כל build_trailer / build_animatic, לפני העלאה לדרייב.
# שימוש:
#   bash tools/post_build_check.sh trailer  <טריילר.mp4> <קובץ כותרות.json>   [תיקיית פלט]
#   bash tools/post_build_check.sh animatic <אנימטיק.mp4>                      [תיקיית פלט]
# מריץ את tools/av_sync_board.py (טריילר: --mode trailer --titles; אנימטיק: מול data/sound_map_cues.json ולוח הקריינות).
# V1 FAIL ("אין דם" – כתם אדום מלא בחלון השחיטה/הזריקה; החלטת מיכאל) = קוד יציאה 1: אסור להעלות.
# חוט הסיקרא (מידות ג,א) ופסי האבנט – קווים דקים – אינם נספרים ב-V1 (שחיקה 3×3, ראה av_sync_board.red_ratio).
# בסוף: board.jpg (ל-png שהכלי מפיק) – להעלות לתיקייה 12 לצד הסרט.
# T-406 (הממציא, לילה יח): אחרי V1 – בדיקות שאינן מעכבות (WARN בלבד, אינן משנות את קוד היציאה):
#   lashon_audit (מספר מופעי "לא אומת" – כל סבב רואה אותו יורד), lashon_refs --check (השדה lashon_refs מעודכן),
#   tamid_continuity (רצף תמיד של שחר: תכנית/קול/קריינות/ערך/מקור). הפלט ב-$OUT/lashon_audit ו-$OUT/continuity.
#   T-438: director_board --check (פריימים מגרסת מודל קודמת וכו') – $OUT/director_board.
# T-1022: jericho_check (תמיד ג,ח) – J3 (שופר/חליל/הזכרת השם ביום חול) מעכב; J1/J4 – WARN. $OUT/jericho.
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KIND="${1:?trailer|animatic}"; VID="${2:?וידאו}"
if [ "$KIND" = trailer ]; then
  TITLES="${3:?קובץ כותרות}"; OUT="${4:-$REPO/work/post_build/$(basename "${VID%.*}")}"
  ARGS=(--mode trailer --titles "$TITLES")
else
  OUT="${3:-$REPO/work/post_build/$(basename "${VID%.*}")}"; ARGS=()
fi
mkdir -p "$OUT"
python3 -I "$REPO/tools/av_sync_board.py" --video "$VID" "${ARGS[@]}" --out "$OUT" > "$OUT/av_sync.log" 2>&1
python3 -I - "$OUT/report.json" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1], encoding='utf-8'))
for c in r['checks']:
    if c['status'] != 'PASS' or c['id'] == 'V1':
        print('%-5s %-3s %s %s' % (c['status'], c['id'], c.get('cue', ''), c.get('detail', '')))
v1 = [c for c in r['checks'] if c['id'] == 'V1' and c['status'] == 'FAIL']
print('POST-BUILD', 'FAIL – V1 אין דם: אסור להעלות' if v1 else 'PASS – אפשר להעלות', '|', r['summary'])
sys.exit(1 if v1 else 0)
EOF
rc=$?
# --- בדיקות שאינן מעכבות (T-406) ---
LA="$(python3 -I "$REPO/tools/lashon_audit.py" --no-queue --out "$OUT/lashon_audit" 2>&1 | head -1)"
echo "WARN  lashon_audit (לא מעכב): ${LA:-לא רץ}"
python3 -I "$REPO/tools/lashon_refs.py" --check > "$OUT/lashon_refs.log" 2>&1 \
  || echo "WARN  lashon_refs (לא מעכב): השדה lashon_refs אינו מעודכן – python3 -I tools/lashon_refs.py"
TC="$(python3 -I "$REPO/tools/tamid_continuity.py" --out "$OUT/continuity" 2>&1 | head -1)"
echo "WARN  tamid_continuity (לא מעכב): ${TC:-לא רץ}"
# T-438 (הממציא, לילה כ): לוח הבמאי כבדיקה – פריים מגרסת מודל קודמת (D1), שוט בלי פריים (D2), QA (D3),
#   תחנה מוצגת בלי שוט (D4), שוט בלי הגדרה ב-shots/ (D5). לא מעכב; הפירוט ב-$OUT/director_board/director_board_check.json.
DB="$(python3 -I "$REPO/tools/director_board.py" --check --out "$OUT/director_board" 2>&1 | head -1)"
echo "WARN  director_board (לא מעכב): ${DB:-לא רץ}"
# הממציא (לילה כ): סדר הרמב"ם (תמידין ומוספין ו; data/rambam_order_tamid.json) בתכנית, בשעון, בקריינות ובקול – לא מעכב.
RO="$(python3 -I "$REPO/tools/rambam_order.py" --out "$OUT/rambam_order" 2>&1 | head -1)"
echo "WARN  rambam_order (לא מעכב): ${RO:-לא רץ}"
# T-1022 (הממציא, לילה מו): "שקט ליריחו" – קולות תמיד ג,ח: כל קול שבסרט ברמה ≥4 (J1), ואין שופר/חליל/הזכרת השם ביום חול (J3 –
#   מעכב: ערכין ב,ג; תמיד ז,ג; ראש השנה ג,ג–ד). J4: לפי <סרט>.sfx.json (נכתב ב-sfx_library.apply_sfx) – כל קול שנוסף נשמע בסרט הסופי.
JC="$(python3 -I "$REPO/tools/jericho_check.py" --video "$VID" --out "$OUT/jericho" 2>&1)"; jrc=$?
echo "JERICHO $(echo "$JC" | head -1)"
if [ $jrc -eq 2 ]; then echo "$JC" | grep '^J3' ; echo "POST-BUILD FAIL – J3 קול אסור ביום חול: אסור להעלות"; rc=1; fi
[ -f "$OUT/board.png" ] && ffmpeg -nostdin -v error -y -i "$OUT/board.png" -q:v 4 "$OUT/board.jpg" && echo "board: $OUT/board.jpg"
exit $rc
