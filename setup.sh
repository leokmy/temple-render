#!/usr/bin/env bash
# setup.sh – מכין מכולה חדשה לעבודה על מודל בית המקדש תוך כ-2–3 דקות.
# שימוש:  bash setup.sh            (מהתיקייה של המאגר)
# תוצאה:  $WORK/model.blend  (המודל העדכני, פרוס)
#         $WORK/tex/          (כל המרקמים שהמודל צריך)
#         python3 -I tools/render_frames.py ...  מוכן לרינדור
# גופני BA Vilna אינם במאגר (פרטיים): אם צריך כותרות – להוריד מתיקיית "גופנים" בדרייב אל $WORK/fonts.
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORK="${WORK:-$REPO/work}"
T0=$(date +%s)
mkdir -p "$WORK/tex" "$WORK/fonts" "$WORK/out"

# 0. ספריות מערכת ש-bpy צריך (במכולות של Claude הן כבר קיימות; ב-GitHub Actions – לא)
if command -v apt-get >/dev/null && ! ldconfig -p | grep -q libXrender.so.1; then
  SUDO=; sudo -n true 2>/dev/null && SUDO=sudo; ${SUDO} apt-get -qq update >/dev/null && $SUDO apt-get -qq install -y libxrender1 libxi6 libxkbcommon0 libsm6 libxxf86vm1 libxfixes3 libgl1 libegl1 >/dev/null || true
fi

# 1. Blender כמודול פייתון (גרסה נעולה – כל הסקריפטים נכתבו עליה)
if ! python3 -c "import bpy" >/dev/null 2>&1; then
  python3 -m pip install -q --break-system-packages bpy==5.3.0 numpy pillow 2>/dev/null \
  || python3 -m pip install -q bpy==5.3.0 numpy pillow
fi
python3 -c "import numpy, PIL" >/dev/null 2>&1 || python3 -m pip install -q --break-system-packages numpy pillow 2>/dev/null || python3 -m pip install -q numpy pillow

# 2. מרקמים: כולם במאגר (Poly Haven CC0 + לוחות Claude/GPT המאושרים)
cp -n "$REPO"/assets/tex/* "$WORK/tex/" 2>/dev/null || true

# 3. המודל העדכני
xz -dkc "$REPO/models/temple_current.blend.xz" > "$WORK/model.blend"
python3 -I "$REPO/tools/relink_tex.py" "$WORK/model.blend" "$WORK/tex" 2>&1 | grep relinked
rm -f "$WORK/model.blend1"
# T-903 (סוכן א, לילה מב): הגרסה הפרוסה = models/VERSION, וגם = ה-VERSION שב-origin/main (בלילה מב נפרס v53 מצ'קאאוט ישן
# בזמן שבמאגר כבר היה v68). אי-התאמה – עצירה: להריץ git pull ואז setup.sh שוב.
MV=$(python3 -I - "$WORK/model.blend" <<'EOF' 2>/dev/null | grep '^MV=' | cut -d= -f2
import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); print('MV=%s' % bpy.context.scene.get('model_version', '?'))
EOF
)
FV=$(cat "$REPO/models/VERSION" 2>/dev/null | tr -d '[:space:]')
RV=$(cd "$REPO" && git fetch -q origin main 2>/dev/null && git show origin/main:models/VERSION 2>/dev/null | tr -d '[:space:]')
echo "גרסת המודל: פרוס $MV, models/VERSION $FV, origin/main ${RV:-?}"
if [ -n "$MV" ] && [ "$MV" != "$FV" ]; then echo "T-903: המודל הפרוס ($MV) אינו models/VERSION ($FV)"; exit 1; fi
# ב-PR (GITHUB_HEAD_REF לא ריק) ענף שבונה גרסת מודל חדשה מקדים בהכרח את origin/main – שם הבדיקה הזו לא חלה.
if [ -z "${GITHUB_HEAD_REF:-}" ] && [ -n "$RV" ] && [ "$RV" != "$FV" ]; then echo "T-903: הצ'קאאוט ישן – models/VERSION $FV, ב-origin/main $RV. הרץ git pull ואז setup.sh שוב"; exit 1; fi

# 4. תאימות לסקריפטים הישנים (r0xx.py, trailer*.py) שמצפים ל-/home/claude/proto
if [ -w /home/claude ] 2>/dev/null || [ "$(id -u)" = 0 ]; then
  mkdir -p /home/claude/proto/full /home/claude/proto/proto
  ln -sfn "$WORK/tex" /home/claude/proto/tex
  ln -sfn "$WORK/tex" /home/claude/proto/proto/tex
  V=$(python3 - "$REPO/models/VERSION" <<'EOF'
import sys
try: print(open(sys.argv[1]).read().strip())
except Exception: print('current')
EOF
)
  ln -sfn "$WORK/model.blend" "/home/claude/proto/full/T-035_temple_full_claude_${V}.blend"
fi

# 5. בדיקת מידות – חובה לפני כל רינדור
python3 -I "$REPO/tools/measure_guard.py" "$WORK/model.blend" > "$WORK/measure_guard.log" 2>&1 || {
  echo "measure_guard: יש כשלים – ראה $WORK/measure_guard.log"; tail -30 "$WORK/measure_guard.log" || true; exit 1; }
echo "measure_guard: $(grep -c ^PASS "$WORK/measure_guard.log") בדיקות עברו"
echo "מוכן תוך $(( $(date +%s) - T0 )) שניות. מודל: $WORK/model.blend  מרקמים: $WORK/tex"
