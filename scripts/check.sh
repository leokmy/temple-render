#!/usr/bin/env bash
# scripts/check.sh – ההגדרה היחידה של "הסבב גמור" (19.12.2026, החלטת מיכאל: בדיקה בכל סבב ובכל דחיפה).
# רץ מן ה-Stop hook בכל סבב (‎--fast), וב-GitHub בכל דחיפה (‎--full).
# קוד יציאה 0 – הכול עבר; 1 – יש כשל. הפלט מסביר מה נכשל.
#
#   bash scripts/check.sh --fast   # כשניה עד דקה: מקורות, ערכים, תחנות, בדיקות מהירות, ו-measure_guard אם יש מודל פרוס
#   bash scripts/check.sh --full   # כל הבדיקות שאינן דורשות bpy, ו-measure_guard חובה (CI מריץ קודם setup.sh)
#
# כשל ותיק שכבר היה ביום ההתקנה רשום ב-scripts/check_baseline.json – הוא לא מפיל, אבל כשל חדש מפיל.
# לתקן כשל ותיק = להוריד את המספר בקובץ הבסיס (מותר רק להוריד; הקובץ נעול לעריכה בסבבים – מבקשים בלוח).
set -u
MODE="${1:---fast}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
PY="python3 -X utf8 -I"
fail=0
note(){ printf '%s\n' "$*"; }
bad(){ printf 'FAIL %s\n' "$*"; fail=1; }

base(){ python3 -I -c "import json,sys;print(json.load(open('scripts/check_baseline.json')).get(sys.argv[1],0))" "$1"; }

# 1. תחנות הפנורמה
$PY tools/pano_stations_check.py >/tmp/chk_pano.txt 2>&1 || bad "pano_stations_check: $(tail -3 /tmp/chk_pano.txt)"

# 2. ציטוטי לשון מול data/texts
$PY tools/verify_quote.py >/tmp/chk_vq.txt 2>&1 || bad "verify_quote: $(tail -3 /tmp/chk_vq.txt)"

# 3. ערכי המחלקה העיונית – לא יותר שגיאות מן הבסיס
$PY tools/validate_entries.py >/tmp/chk_ve.txt 2>&1
n=$(grep -c '^שגיאה' /tmp/chk_ve.txt || true); b=$(base validate_entries_errors)
if [ "${n:-0}" -gt "$b" ]; then bad "validate_entries: $n שגיאות (בבסיס $b) – נוספו שגיאות חדשות:"; grep '^שגיאה' /tmp/chk_ve.txt | tail -5; fi

# 4. מקור דף הסיור מותר במאגר (בלי גופנים מוטמעים וכו')
if [ -f player/tour/index.src.html ]; then $PY tools/tour_source.py check player/tour/index.src.html >/tmp/chk_ts.txt 2>&1 || bad "tour_source: $(tail -3 /tmp/chk_ts.txt)"; fi

# 5. גופנים וסודות אסורים במאגר הציבורי
f=$(git ls-files | grep -Ei '\.(otf|ttf|woff2?)$' || true); [ -z "$f" ] || bad "גופנים במאגר הציבורי: $f"
f=$(git ls-files | grep -Ei '(^|/)\.env|\.pem$|id_rsa' || true); [ -z "$f" ] || bad "קובץ סודות במאגר: $f"

# 6. בדיקות יחידה (בלי bpy)
known=$(python3 -I -c "import json;print(' '.join(json.load(open('scripts/check_baseline.json')).get('known_failing_tests',[])))")
if [ "$MODE" = "--full" ]; then tests=$(grep -L 'import bpy' tools/test_*.py | xargs -n1 basename); else tests=$(cat scripts/fast_tests.txt); fi
for t in $tests; do
  case " $known " in *" $t "*) continue;; esac
  timeout 300 $PY "tools/$t" >/tmp/chk_t.txt 2>&1; r=$?
  [ $r -eq 0 ] || [ $r -eq 77 ] || bad "$t (קוד $r): $(tail -2 /tmp/chk_t.txt)"
done

# 7. measure_guard – המידות ההלכתיות
MODEL="${WORK:-$ROOT/work}/model.blend"
if [ -f "$MODEL" ] && python3 -c "import bpy" >/dev/null 2>&1; then
  python3 -I tools/measure_guard.py "$MODEL" >/tmp/chk_mg.txt 2>&1 || bad "measure_guard: $(grep FAIL /tmp/chk_mg.txt | head -5)"
  note "measure_guard: $(grep -c '^PASS' /tmp/chk_mg.txt) PASS"
elif [ "$MODE" = "--full" ]; then bad "measure_guard לא רץ: אין $MODEL או bpy (להריץ קודם WORK=\$PWD/work bash setup.sh)"
else note "measure_guard: דולג (אין מודל פרוס בסבב הזה)"; fi

if [ $fail -eq 0 ]; then note "check.sh $MODE: הכול עבר"; else note "check.sh $MODE: יש כשלים – לתקן לפני סיום הסבב"; fi
exit $fail
