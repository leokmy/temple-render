#!/usr/bin/env python3
# סיור גרסה 39 (סוכן ב, לילה כב): "תמונת המקדש" – מטליא את index.html של הסיור (ארטיפקט 3GmctFGvQ3BhSzWW3zxa8g):
# גוש gptStills (מיפוי תחנות avoda_path ← תמונות GPT שעברו בדיקה, data/gpt_keyframes_review.md), כרטיס Ken Burns עם מקור ותג
# "הדמיה אמנותית – לא מקור מידה", רקע לחלון התחנה, הגדלה בלחיצה, וקישור לדף "סדר העבודה – אביי והרמב"ם" (T-450).
# התמונות עצמן (gpt/Kxx.jpg, 1280px, ~150KB) – רק בארטיפקט הפרטי ובדרייב תיקייה 04, לא במאגר הציבורי.
# K01 (אווירה בלבד) ו-K07 (15 מעלות – אין תחנה מתאימה) לא ממופות; שחיטה וזריקה – בלי תמונה.
# T-480 (בודק הלכתי): K12 (השער הגדול) הוסרה – מעוכבת; K03 ו-K13 חתוכות בנתוני התמונה עצמם (לא ב-CSS), כדי שגם ההגדלה
# לא תראה את השולחן: K03 [0.34,0.05,1.0,0.7173], K13 [0.0,0.16,0.76,0.92] (x0,y0,x1,y1 יחסי) – כמו shots/gpt_teaser_v2_live.json.
CROPS = {"K03": [0.34, 0.05, 1.0, 0.7173], "K13": [0.0, 0.16, 0.76, 0.92]}  # להפעיל על ה-PNG המקורי לפני ההקטנה ל-1280px
HELD = ["K12"]  # מעוכבות – לא בסיור
# שימוש: python3 -I tools/tour_gpt_stills.py <index.html>
import json,sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
RO='https://claude.ai/artifact/QBgPAUewEz4R1ycoXqjCJx'
G={"title":"תמונת המקדש","task":"T-r39","label":"הדמיה אמנותית – לא מקור מידה",
 "credit":"GPT (gpt-image-2.5-flare) דרך פיגמה; נבדק בעין הלכתית – data/gpt_keyframes_review.md",
 "stations":{
 "moked":{"k":"K08","t":"בית המוקד – הכהנים ישנים","ref":"תמיד א,א","n":"פרחי כהונה ישנים על הרצפה, הזקנים על הספסלים, המפתחות תלויים.","m":"a"},
 "payis1":{"k":"K09","t":"הפייס – מי תורם את המזבח","ref":"תמיד א,ב; יומא כב,א","n":"מבט רחב בלבד – הממונה נוטל מצנפת מראש אחד להתחיל ממנו (יומא כה,א).","m":"b"},
 "payis2":{"k":"K09","t":"הפייס – אצבעות מורמות","ref":"תמיד ג,א; יומא כב,א","n":"אותה לשכה, הפייס השני – מבט רחב בלבד.","m":"c"},
 "kitot":{"k":"K05","t":"שתי כתות באבוקות","ref":"תמיד א,ג","n":"אלו מהלכין במזרח ואלו מהלכין במערב – באבוקות דולקות.","m":"b"},
 "kiyor1":{"k":"K10","t":"קידש ידיו ורגליו מן הכיור","ref":"תמיד א,ד; זבחים יט,ב","n":"כיור נחושת בדדים; יד ימין ורגל ימין יחד.","m":"a"},
 "trumat_hadeshen":{"k":"K11","t":"ולא נר בידו – לאור המערכה","ref":"תמיד א,ד","n":"כבש חלק בלי מדרגות, מחתת כסף בידו.","m":"c"},
 "maarachot":{"k":"K02","t":"המזבח, הכבש ועמוד העשן","ref":"אבות ה,ה","n":"הכבש בדרום המזבח; כיוון המצלמה אינו תואם (ההיכל במערב) – אווירה.","m":"a"},
 "barkai":{"k":"K06","t":"ברקאי – האיר פני כל המזרח","ref":"תמיד ג,ב","n":"הצופה על החומה, מגבו.","m":"b"},
 "hatava5":{"k":"K03","t":"המנורה – הטבת חמש נרות","ref":"יומא לג,א; רמב\"ם תמידין ומוספין ו,ג","n":"שבעה נרות, קנים עגולים (חיתוך – בלי השולחן).","m":"c"},
 "hatava2":{"k":"K03","t":"המנורה – הטבת שתי נרות","ref":"תמיד ו,א","n":"שבעה נרות, קנים עגולים.","m":"b"},
 "ketoret":{"k":"K13","t":"הקטורת על מזבח הזהב","ref":"תמיד ו,ג","n":"כהן יחיד מגבו, ענן הקטורת; המנורה בדרום, 7 נרות 3+1+3 (חיתוך – בלי השולחן).","m":"a"},
 "shir":{"k":"K04","t":"הלויים על הדוכן, העם משתחווה","ref":"תמיד ז,ג","n":"שלוש מעלות לדוכן, הלויים פניהם למערב.","m":"c"}}}
for k,v in G["stations"].items(): v["img"]="gpt/%s.jpg"%v["k"]
CSS='''/* r39 "תמונת המקדש" – תמונת GPT פוטוריאליסטית בכרטיס התחנה (Ken Burns) ורקע שקוף לחלון התחנה; הדמיה בלבד, לא מקור מידה */
#apanel.gbg{background-image:linear-gradient(rgba(15,12,8,.84),rgba(15,12,8,.93)),var(--gbg);background-size:cover;background-position:50% 50%;animation:gbgPan 40s ease-in-out infinite alternate}
@keyframes gbgPan{from{background-position:50% 50%,20% 35%}to{background-position:50% 50%,80% 65%}}
#apanel .agpt{position:relative;margin:6px 0 8px;border-radius:10px;overflow:hidden;border:1px solid #b8892e;background:#000;aspect-ratio:16/9;cursor:zoom-in}
#apanel .agpt img{display:block;width:100%;height:100%;object-fit:cover;transform-origin:50% 50%;animation:kbA 22s ease-in-out infinite alternate;will-change:transform}
#apanel .agpt[data-m=b] img{animation-name:kbB}#apanel .agpt[data-m=c] img{animation-name:kbC}
@keyframes kbA{from{transform:scale(1.03) translate(0,0)}to{transform:scale(1.16) translate(-2.5%,-1.5%)}}
@keyframes kbB{from{transform:scale(1.16) translate(2%,1%)}to{transform:scale(1.04) translate(-1%,0)}}
@keyframes kbC{from{transform:scale(1.05) translate(2.5%,-1%)}to{transform:scale(1.15) translate(-2%,1.5%)}}
#apanel .agpt .gl{position:absolute;top:8px;right:8px;font:600 11px Assistant,sans-serif;background:rgba(0,0,0,.62);color:#f4ead6;border:1px solid rgba(233,199,122,.6);border-radius:9px;padding:2px 8px}
#apanel .agpt figcaption{position:absolute;inset:auto 0 0 0;padding:22px 12px 8px;background:linear-gradient(transparent,rgba(0,0,0,.78));font-size:12px;line-height:1.4;color:#f4ead6}
#apanel .agpt figcaption b{display:block;font:700 16px "Frank Ruhl Libre",serif;letter-spacing:.2em;color:#e9c77a}
#apanel .agpt figcaption small{opacity:.8}
#gptBox{position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.92);display:grid;place-items:center;padding:16px;direction:rtl;cursor:zoom-out}
#gptBox img{max-width:100%;max-height:calc(100vh - 110px);border-radius:8px}
#gptBox p{color:#f4ead6;font-size:13px;margin:8px 0 0;text-align:center;max-width:900px}
#apanel .alash a.ro{color:#e9c77a}
@media(prefers-reduced-motion:reduce){#apanel .agpt img,#apanel.gbg{animation:none}}
@media(max-width:600px){#apanel .agpt figcaption small{display:none}}
'''
JS='''
// ---- r39 "תמונת המקדש": תמונת GPT שעברה בדיקה (data/gpt_keyframes_review.md) בכרטיס התחנה, ב-Ken Burns, וכרקע לחלון התחנה. הדמיה – לא מקור מידה; בלי דם (הזריקה – בלי תמונה).
const GPS=embedded('gptStills')||{stations:{}};
function gptOf(s){return s&&s.key!=='zrika'&&s.key!=='shechita'?GPS.stations[s.key]:null;}
function gptHTML(s){const g=gptOf(s);if(!g)return '';
  return '<figure class="agpt" data-m="'+esc(g.m||'a')+'" role="button" tabindex="0" aria-label="'+esc(GPS.title)+' – '+esc(g.t)+' (הגדלה)"><img alt="'+esc(g.t)+'" src="'+esc(g.img)+'" loading="lazy" width="1280" height="720">'+
   '<span class="gl">'+esc(GPS.label)+'</span><figcaption><b>'+esc(g.t)+'</b>'+esc(g.ref)+' · '+esc(g.n||'')+'<br><small>'+esc(GPS.credit)+' · '+esc(g.k)+'</small></figcaption></figure>';}
function gptBind(s){const g=gptOf(s);
  if(g){ap.classList.add('gbg');ap.style.setProperty('--gbg','url("'+g.img+'")');}else{ap.classList.remove('gbg');ap.style.removeProperty('--gbg');}
  const f=ap.querySelector('.agpt');if(!f)return;const im=f.querySelector('img');im.onerror=()=>{f.remove();ap.classList.remove('gbg');};
  const open=()=>{const b=document.createElement('div');b.id='gptBox';b.innerHTML='<img alt="'+esc(g.t)+'" src="'+esc(g.img)+'"><p><b>'+esc(g.t)+'</b> – '+esc(g.ref)+'. '+esc(g.n||'')+' <i>'+esc(GPS.label)+'.</i></p>';
    b.onclick=()=>b.remove();document.addEventListener('keydown',function k(e){if(e.key==='Escape'){b.remove();document.removeEventListener('keydown',k);}});document.body.appendChild(b);};
  f.onclick=open;f.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();open();}};}
window.__gpt={GPS,gptHTML,gptOf};
'''
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:60],h.count(a)); h=h.replace(a,b)
# CSS: before second </style> (line 392)
i=h.index('#apanel .afilm{display:flex'); j=h.index('</style>',i); h=h[:j]+CSS+h[j:]
# data block after filmThumbs script
i=h.index('<script type="application/json" id="filmThumbs">'); j=h.index('</script>',i)+9
h=h[:j]+'\n<script type="application/json" id="gptStills">'+json.dumps(G,ensure_ascii=False).replace('</','<\\/')+'</script>'+h[j:]
# JS functions before window.__am
rep("window.__am={AM,", JS+"window.__am={AM,")
rep("lrHTML(s)+dispHTML(s)+filmHTML(s)+", "lrHTML(s)+dispHTML(s)+gptHTML(s)+filmHTML(s)+")
rep("  dfBind(s);\n", "  dfBind(s);gptBind(s);\n")
rep("""'<p class="alash">התיאורים במילים שלנו. הסדר: '+esc(AVD.order_source||'')+'</p>';""",
    """'<p class="alash">התיאורים במילים שלנו. הסדר: '+esc(AVD.order_source||'')+' · <a class="ro" href="%s" target="_blank" rel="noopener">שני הסדרים זה מול זה – אביי והרמב"ם ↗</a></p>';"""%RO)
rep('גרסה 38 · 9.12.2026 – חדש: ', 'גרסה 39 · 9.12.2026 – חדש: "תמונת המקדש" – ב"סדר העבודה", ב-12 תחנות, תמונה פוטוריאליסטית (GPT, עברה בדיקה הלכתית) בתנועת מצלמה איטית ורקע לחלון התחנה, עם מקור ותג "הדמיה אמנותית – לא מקור מידה"; לחיצה – הגדלה. בתחתית כל תחנה – קישור לדף "שני הסדרים זה מול זה". קודם לכן (גרסה 38): ')
open(p,'w',encoding='utf-8').write(h); print('ok',len(h))
