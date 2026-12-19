#!/usr/bin/env bash
# Stop hook: סבב לא מסתיים כש-check.sh נכשל. עד 3 ניסיונות לסשן, כדי שבדיקה שבורה לא תתקע סבב לנצח.
# קוד 0 = מותר לסיים; קוד 2 = הבדיקה נכשלה, Claude ממשיך לעבוד (stderr מוצג לו).
in=$(cat)
sid=$(printf '%s' "$in" | python3 -I -c "import json,sys;print(json.load(sys.stdin).get('session_id','x'))" 2>/dev/null || echo x)
cnt="/tmp/temple_stop_${sid}"
n=$(cat "$cnt" 2>/dev/null || echo 0)
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 2
if bash scripts/check.sh --fast >/tmp/temple_stop_out.txt 2>&1; then rm -f "$cnt"; exit 0; fi
n=$((n+1)); echo "$n" > "$cnt"
if [ "$n" -gt 3 ]; then
  echo "check.sh נכשל 3 פעמים בסבב הזה. מסיימים, ורושמים את הכשל בראש data/board.md כדי שהסבב הבא יתחיל ממנו." >&2
  exit 0
fi
{ echo "check.sh נכשל (ניסיון $n מתוך 3). תקן לפני שתסיים:"; grep -E '^FAIL|measure_guard' /tmp/temple_stop_out.txt | head -20; } >&2
exit 2
