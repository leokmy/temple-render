# בקשה ל-Gemini – "מן הרינדור" לפריימי v79 – סבב תחנה 6 (12.12.2026)

> **כלל מחייב – כיסוי ראש (החלטת מיכאל, 13.12.2026; עודכן בסבב תחנה 9):** "כולם על כיסויי ראש כיפות וכדו'". אין להפיק ואין להעביר תמונה שיש בה דמות גלוית ראש. כהנים – מצנפת פשתן לבנה; לויים וישראלים – כיסוי ראש פשוט של בד המכסה את כל הקרקפת. השורה נוספה לפסקת "Rules that must hold" בכל נוסח שבקובץ הזה; מי שמדביק נוסח ישן ממקום אחר – יוסיף אותה בסופו:
>
> `Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.`

הוכן על ידי סוכן ה (במאי התמונות). ממשיך את data/gemini_request_12-12_station4.md (R04–R15) ואת data/gemini_request_12-12_station5.md (R01b, R02b, R16b, R03c, K69b, K68b-R, K65b-R) – שניהם נשארים תקפים. כאן חמישה נוסחים חדשים, R18–R22, לפריימי מודל v79 מריצת החווה 49024433321 (1280x720, 32 דגימות) שעברו visual_qa ונבדקו בעין בתחנה 6; ועוד פסקה מתוקנת אחת ל-R01b (T-1269). המספר R17 שימש ב-data/gpt_keyframes_review.md לתמונת V75_kevesh_yachas_c, ולכן המספור כאן מתחיל ב-R18.

בדרייב 01 (Google Doc, טקסט בלבד): 1zDO2W_TDkrDaZT-MwZlBAFIEs-HhmFGLqFjuWtME0MI – שם הנוסח כתוב בחלקים (חלק משותף, שורת אור ופסקת שוט); כאן כל נוסח מלא.

**הבודק ההלכתי בדק (תחנה 6, T-1291; data/checker_station6.md סעיף 4): חמשת הנוסחים R18–R22 והפסקה המתוקנת של R01b עוברים.** תוקנו בידו שלושה מראי מקום (מקום המערכות; זיהוי המערכה הקטנה שב-TF_07; ייחוס ציפוי החזית). רצפת ההיכל – שאלה פתוחה (T-1304), אינה מעכבת את הנוסחים. הכרעות העין שלמטה הן של סוכן ה; הבודק ראה את תשעת הפריימים ומסכים להן.

## איך מפיקים

1. מצרפים ל-Gemini את **רינדור המקור הנקוב** (בתחנה: `outbox/frames_v79_run49024433321/`; במאגר: ענף `frames/49024433321`) ומדביקים את הנוסח כולו.
2. שומרים בשם הנקוב, **לדרייב 04 בלבד – לא למאגר** (המאגר ציבורי).
3. מריצים `python3 -I tools/render_vs_gen_check.py --render <הרינדור> --gen <התוצאה>` – FAIL = לא להציג כ"נאמנה למודל". **הכלי בודק מבנה בלבד ואינו רואה החלפת חומר** (זהב שנעשה אבן, נחושת שנעשתה זהב) – לכן אחריו בדיקת עין לפי הרשימה שבסוף, ואחריה הבודק ההלכתי.
4. אם Gemini מסרב – הנוסח הקצר שבסוף המסמך, עם אותו רינדור ועם פסקת "Shot-specific" של השוט. אם הזיז או הוסיף – להפיק שוב ולהוסיף בראש: "You changed the geometry / added objects. Repaint again and change nothing except surface, light and atmosphere."
5. ל-Veo: מצלמה קבועה בלבד ("locked-off static camera, no tilt, no push-in"); לא להזכיר אש כשאין אש בתמונה.

## טבלת ההפקות

| # | שם הקובץ לתוצאה | רינדור המקור להעלאה | visual_qa | הכרעת העין |
|---|---|---|---|---|
| R18 | GEMINI_R18_azara_rachav_se.png | V79_azara_rachav_se.jpg | עבר | ראוי – מועמד ראשון |
| R19 | GEMINI_R19_azara_milmaala.png | V79_azara_rachav_se_b.jpg | עבר | ראוי – מועמד ראשון |
| R20 | GEMINI_R20_lechem_hapanim.png | V79_lechem_ne.jpg | עבר | ראוי |
| R21 | GEMINI_R21_menorah_hatava.png | V50_menorah_5of7.jpg | עבר | ראוי (לספור קנים ונרות אחרי ההפקה) |
| R22 | GEMINI_R22_maarachot.png | TF_07_maarachot_a.jpg | עבר | ראוי בהסתייגות |
| R01b | GEMINI_R01b_ulam.png (הפקה חוזרת) | K_ulam – כמו במסמך תחנה 5 | – | פסקת Shot-specific מתוקנת (T-1269), בסוף המסמך |

פריימים שלא נכנסו לבקשה: TF_05_trumat_hadeshen_a, TF_09_barkai_a, TF_18_machta_a (לא ראויים כמות שהם – הנימוקים בסעיף "פריימים שאינם ראויים"), ו-TF_11_shaar_heichal_a (נכשל ב-visual_qa – T-1271).

## סעיף האיסורים האחיד (מופיע מילה במילה בכל נוסח – זהה לתחנה 5)

```
DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.
```

---
## 1. R18 – העזרה מדרום-מזרח – הכבש, המזבח, עמוד העשן וחזית האולם

- **שם הקובץ לתוצאה:** `GEMINI_R18_azara_rachav_se.png`
- **רינדור המקור להעלאה:** `outbox/frames_v79_run49024433321/V79_azara_rachav_se.jpg` (מודל v79, 1280x720; visual_qa עבר).
- **מה נראה בעין (תחנה 6):** מצוין: 0% חסימה, חזית האולם נקראת כזהב (לוחות עם קווי חיבור), חמש האמלתראות מעל הפתח, גפן הזהב בפנים, כבש חלק בחזית, מזבח לבן עם חוט הסקרא וקרנות מרובעות, עמוד עשן צר, כיור נחושת בתחתית שמאל, כהנים זעירים מגבם או מרחוק. חסרונות: העשן אפור-כהה ודק; האש – גזירים זוהרים בלי להבה; פתח כהה בתחתית שמאל של האולם אינו מזוהה לצופה.
- **מקור:** מזבח 32 על 32, קרנות, חוט הסקרא – מידות ג,א (M021); כבש 32 על 16, חלק – מידות ג,ג; שמות כ,כג (M033, M034); פתח האולם 40 על 20 וחמש אמלתראות של מילא על גביו – מידות ג,ז (M043, M132); גפן הזהב – מידות ג,ח; האולם 100 על 100 – מידות ד,ו–ז (M047); ציפוי הזהב בחזית – כלל נעול של הפרויקט (מידות ד,א, M064, מדברת על פנים "הבית", לא על חזית האולם); הכיור נחושת – שמות ל,יח (M102); מקומו – מידות ג,ו (M101); 12 מעלות בין האולם למזבח – מידות ג,ו (M039); עמוד העשן – אבות ה,ה; בגדי כהונה ואבנט – רמב"ם כלי המקדש ח,א (M109); ח,יט (M076).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The huge wall at the left is the gold-plated porch facade: polished gold sheets from edge to edge, with the same fine joint lines as the render - NOT limestone, NOT masonry. Above the tall opening keep the five stacked beams exactly as in the render, the same alternating light and dark bands - do not turn them into a cornice, a pediment or a carving. Inside the opening keep the white marble wall, the trellis and the golden vine exactly as they are - no timber ceiling, no beams. One straight, narrow, vertical column of pale grey smoke rises from the altar fire exactly where the render shows it, to above the porch roof - a pillar, not a cloud; it does not bend or spread; the soft shadow it throws on the gold wall may stay. Living orange flames only inside the wood-pile area the render shows on the altar top - do not enlarge the fire bed. The altar is whitewashed white with the thin painted red line; its corner horns stay plain square blocks. The ramp in the foreground is one smooth white inclined plane - no steps, no railing, no carpet. The large basin on its stand at the lower left, at the foot of the porch steps, is the laver: warm reddish-brown polished COPPER - not gold, not brass-yellow. The dark opening under the facade at the lower left stays a plain dark opening. The priest standing on the altar keeps his pose and stays a small figure; his face is a soft featureless shape - no beard. Keep the thin clouds where the render has them. At the right keep the plain gateways and the court wall exactly as they are; columns only where the render shows them.

Output aspect ratio 16:9, same framing as the render.
```

## 2. R19 – העזרה מלמעלה – הכבש לכל אורכו, שלוש המערכות, הדוכן

- **שם הקובץ לתוצאה:** `GEMINI_R19_azara_milmaala.png`
- **רינדור המקור להעלאה:** `outbox/frames_v79_run49024433321/V79_azara_rachav_se_b.jpg` (מודל v79, 1280x720; visual_qa עבר).
- **מה נראה בעין (תחנה 6):** מצוין: הכבש נראה לכל אורכו וחלק, שלוש מערכות על גג המזבח (גדולה דולקת ושתיים קטנות), חוט הסקרא, כיור נחושת, חזית זהב, אמלתראות, שורות העומדים במזרח, שולחנות וננסים בצפון המזבח. חסרונות: פס כחול באופק נראה כים; משטח בז' חלק גדול בקצה ימין (גג) – המחולל ירצה לרצף אותו; העשן כהה ודק מאוד; "ערימת סלעים" זהובה מעל כותל העזרה (נוף ארעי).
- **מקור:** כמו R18, ועוד: שלוש מערכות של אש בכל יום – רמב"ם תמידין ומוספין ב,ד (כרבי יוסי, יומא ד,ו; לרבי יהודה שתים); מקומן – שם ב,ז–ט (אומת: הגדולה במזרח המזבח – ב,ז; השנייה של קטורת מכנגד קרן מערבית דרומית, משוכה ארבע אמות לצפון – ב,ח; השלישית בכל מקום שירצה – ב,ט); תמיד ב,ד–ה; שולחנות, ננסין וטבעות בצפון המזבח – מידות ג,ה; דוכן הלויים ומעלותיו – מידות ב,ו; שני השולחנות במערב הכבש – שקלים ו,ד (M147).

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: gleaming white marble and warm Jerusalem limestone with rich fine texture, deep polished gold with strong warm highlights, a deep clear blue sky, low golden morning sunlight from the east with long soft shadows exactly where the render has them, saturated rich colours, crisp fine detail, high dynamic range.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: Seen from high above the south-east. The huge wall at the left is the gold-plated porch facade: polished gold sheets with the render's fine joint lines - NOT limestone. Above the tall opening keep the five stacked beams exactly as in the render; inside it keep the white marble wall, the trellis and the golden vine - no timber ceiling. The ramp runs up to the altar as one long smooth white inclined plane, seen in its full length - no steps, no landings, no railing. On the flat top of the altar there are THREE wood-piles: one large pile burning and two small piles - keep all three, each in its place and size; do not merge them, do not add a fourth, flames only where the render shows fire. One straight narrow vertical column of pale grey smoke rises from the large fire exactly where the render shows it. The altar is whitewashed white with the thin painted red line and plain square horns. The basin on its stand near the porch steps is the laver: reddish-brown polished COPPER - not gold. The small tables and low posts beyond the altar and the rows of standing people at the lower right stay exactly as they are - same number, same places, same clothes colours. The large plain tan surface along the right edge is a flat plain roof: keep it flat and plain - no tiles, no parapet, no battlements. The pale blue band on the far horizon is distant morning haze - not sea, not a lake; keep the low skyline exactly as the render shows it - no city, no towers, no domes. Keep the thin clouds where the render has them.

Output aspect ratio 16:9, same framing as the render.
```

## 3. R20 – ההיכל – שלחן לחם הפנים, המנורה, מזבח הזהב והפרוכת

- **שם הקובץ לתוצאה:** `GEMINI_R20_lechem_hapanim.png`
- **רינדור המקור להעלאה:** `outbox/frames_v79_run49024433321/V79_lechem_ne.jpg` (מודל v79, 1280x720; visual_qa עבר).
- **מה נראה בעין (תחנה 6):** טוב: שלחן לחם הפנים בצפון (ימין, קרוב) עם שתי המערכות, הסניפים והקנים; המנורה בדרום (שמאל, רחוק) – 7 נרות דולקים, קנים עגולים, ולפניה אבן שלוש המעלות; מזבח הזהב בפינה השמאלית התחתונה; הפרוכת ממלאת את המערב באריג בלי דמויות; כותל דרום זהב חלק, אין חלונות, אין אנשים. חסרונות: הפריים כהה (בהירות 78); הלחם חום כהה כעץ; מרכז הפריים ריק (רצפה); הרצפה אבן חומה מרוצפת – לבדיקת הבודק מול "כל הבית טוח בזהב".
- **מקור:** שלחן בצפון, מנורה בדרום, מזבח הזהב ביניהם משוך כלפי חוץ – רמב"ם בית הבחירה ג,יז; שמות כו,לה; לחם הפנים: שתים מערכות, שש המערכת – ויקרא כד,ה–ו; צורתו כתיבה פרוצה – מנחות צד,ב; סניפין וקנים – מנחות יא,ו; אבן לפני המנורה ובה שלוש מעלות – תמיד ג,ט; שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז; קנים עגולים – כלל נעול של הפרויקט; הפרוכת – שמות כו,לא; שקלים ח,ה (בלי כרובים עד הכרעת מיכאל, T-1229); כל הבית טוח בזהב – מידות ד,א (M064). מקורות השוט במודל (סוכן א): שמות כו,לא; שקלים ח,ה; יומא עא,ב; מנחות צח,ב.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is the small flames of the lampstand and their warm reflection on the gold - deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No sunbeams, no daylight, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: This is the inside of the Sanctuary. The wall at the left is smooth polished gold plating - no windows, no reliefs, no carvings, no palm trees, no cherubs, no panels, no beams; do not show a ceiling. The whole back of the hall is the great woven curtain: one hanging woven cloth with soft vertical folds, in the render's blue, purple and crimson weave, closed and covering the full width and height exactly as in the render - no embroidery, no pictures, no figures, no eagles, no cherubs, no fringe, no tie-backs, no rod, no rings; it is not drawn aside. At the right stands the golden table of the showbread: keep its legs, its upright side supports, its rods and the two stacks of loaves exactly as in the render - same number of tiers, same shape; the loaves are plain baked wheat bread, light golden-brown, in the folded open-box shape the render shows; no cloth, no bowls, no cups, no jugs and no extra dishes on or around the table. Far at the left stands the golden lampstand: exactly seven lamps on round curved branches, seven small steady flames, same size as in the render; in front of it keep the small plain stone block of three steps. At the lower left corner is the small golden incense altar - a plain square golden altar with small corner horns, solid to the floor, nothing on it, no smoke rising from it. Keep the floor exactly as the render shows it. There are no people in this shot - add none.

Output aspect ratio 16:9, same framing as the render.
```

## 4. R21 – המנורה מקרוב – אחרי הטבת חמש נרות

- **שם הקובץ לתוצאה:** `GEMINI_R21_menorah_hatava.png`
- **רינדור המקור להעלאה:** `outbox/frames_v79_run49024433321/V50_menorah_5of7.jpg` (מודל v79, 1280x720; visual_qa עבר).
- **מה נראה בעין (תחנה 6):** טוב: תקריב על המנורה – קנה אמצעי ושישה קנים עגולים, שבעה נרות דולקים (חמישה מלאים, שניים קטנים ועמומים – נרות 3 ו-4), גביעים וכפתורים על כל קנה, הפרוכת מימין, כותל זהב משמאל, אין אדם. חסרונות: הפריים כהה (בהירות 58); השלהבות זעירות; בסיס המנורה מחוץ לפריים; סיכון ידוע – מחוללים מוסיפים קנים ונרות (לספור אחרי כל הפקה).
- **מקור:** המנורה, קניה, גביעיה, כפתוריה ופרחיה – שמות כה,לא–מ; רמב"ם בית הבחירה ג,ב–ג; מקשה זהב – שמות כה,לו; שבעת נרותיה מעכבין – רמב"ם בית הבחירה ג,ז; הטבת חמש נרות ואחר כך שתים – תמיד ג,ט; יומא לג,א; תמיד ו,א; קנים עגולים – כלל נעול של הפרויקט (בציור המיוחס לרמב"ם הקנים ישרים – הדעה האחרת); מקומה בדרום – רמב"ם בית הבחירה ג,יז; הפרוכת – שמות כו,לא.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: this is a closed interior with no windows. The only light is the small flames of the lampstand and their warm reflection on the gold - deep polished gold with soft warm highlights, rich deep shadows, real woven cloth, saturated rich colours, crisp fine detail, high dynamic range. No sunbeams, no daylight, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: The golden lampstand is the whole subject. Count before you paint: ONE central shaft and SIX branches, three on each side; every branch is a smooth ROUND curved arc rising to the same height as the centre - never straight, never angular; SEVEN lamps in one row at the top - no eighth lamp, no ninth, no extra branch. Keep on every branch the same stack of cups and knobs as in the render - same number, same places, same sizes; add no ornaments, chains, leaves, engravings, gems or handles. The whole lampstand is one piece of beaten pure gold: deep polished gold with soft warm reflections. The base is outside the frame - do not invent a base and do not change the framing. Each lamp keeps exactly the flame the render shows: the two flames that are smaller and dimmer in the render stay smaller and dimmer, the other five stay full - seven small quiet flames in all; no large fire, no sparks, no smoke. Behind the lampstand at the right keep the woven curtain as a plain woven cloth in blue, purple and crimson with soft folds - no figures, no embroidery; at the left keep the plain smooth gold wall - no windows, no reliefs. Keep the floor as the render shows it. No people, no hands, no tools, no vessels.

Output aspect ratio 16:9, same framing as the render.
```

## 5. R22 – ראש המזבח בלילה – המערכה הגדולה, התפוח ומערכה קטנה

- **שם הקובץ לתוצאה:** `GEMINI_R22_maarachot.png`
- **רינדור המקור להעלאה:** `outbox/frames_v79_run49024433321/TF_07_maarachot_a.jpg` (מודל v79, 1280x720; visual_qa עבר).
- **מה נראה בעין (תחנה 6):** ראוי בהסתייגות: המערכה הגדולה דולקת (ימין), התפוח לפניה, מערכה קטנה משמאל בחזית, קרן מרובעת בקצה, אין אדם ואין דבר על האש. חסרונות שהנוסח מתקן והמודל צריך לתקן: האש כתם לבן שרוף (1.3% פיקסלים שרופים); עמוד העשן נראה כגליל לבן אטום; התפוח נראה ככיפת אבן מרחפת (צל מנותק); גג המזבח נראה כאדמה סדוקה; הפריים בהיר מאוד (167) אף שהשעה לילה.
- **מקור:** שלוש מערכות של אש בראש המזבח בכל יום – רמב"ם תמידין ומוספין ב,ד (כרבי יוסי, יומא ד,ו; לרבי יהודה שתים); מקומן – שם ב,ז–ט (אומת – ראה R19); מערכה גדולה ומערכה שנייה לקטורת – תמיד ב,ד–ה; התפוח באמצע המזבח – תמיד ב,ב; אש תמיד תוקד על המזבח – ויקרא ו,ו; אבנים שלמות – דברים כז,ו; מלבנים את המזבח – מידות ג,ד (M032); קרנות – מידות ג,א (M021); עמוד העשן – אבות ה,ה. הבודק (תחנה 6): לפי מקום המצלמה (-84.4, 35.58, מבט למזרח-צפון-מזרח) ומקום העצמים במודל (fire__volume_T104_kiyum ב-x ‎-79.1..-76.9, y 41.4..43.5; מערכת הקטורת ליד הקרן המערבית-דרומית, מדרום למצלמה ומחוץ לפריים) – המערכה הקטנה שבפריים היא **השלישית, של קיום האש** (רמב"ם תמידין ומוספין ב,ד; ב,ט: "אין עליה כלום אלא לקים מצות האש... ומצית בה את האש"). חושב מן הנתונים, לא נפתח המודל ב-Blender.

### נוסח להדבקה

```
Attached is a render from our measured 3D model of the Second Temple in Jerusalem. Repaint it as a vivid, powerful, ultra-photorealistic cinematic photograph. Keep geometry, camera and proportions exactly; change only surface realism and light. The vivid look comes ONLY from materials, light and colour - never from changing the structure, the scale or the camera.

THE ATTACHED RENDER IS THE GROUND TRUTH FOR GEOMETRY AND SCALE. Keep EXACTLY: the camera position, angle, lens and framing; every wall, opening, step, ramp, vessel and object - same place, same size, same shape, same proportions; the number of people, and each person's position, size, pose and facing direction. Do not move the camera closer, do not enlarge the altar, the fire or the people. Do not add, remove, move, resize, rotate or redesign anything.

DO NOT ADD anything that is not in the render: no ceiling beams, no timber ceilings, no columns, pillars, colonnades, cornices, towers, battlements, windows, doors or reliefs; no furniture - no chairs, stools, benches or extra tables; no extra vessels, people, animals, plants, buildings, city or landscape; no clouds unless the render has them; no rivets or studs on the gold; no beards, no hair, no faces; no cloth tails hanging from the turbans; no second fire. DO NOT CHANGE any material into another: gold stays gold, copper stays copper (never put gold on copper), silver stays silver, white marble stays white marble, the whitewashed altar stays white, wood stays wood. The large flat tan or beige surfaces of the tall porch facade are GOLD PLATING - paint them as polished gold sheets, never as limestone blocks, marble or pillars.

Change ONLY surface detail, light and atmosphere: it is night, just before dawn. The only light is the fire itself - warm orange firelight on the pale altar top, falling off into darkness; the walls behind stay dark. Living flames, glowing embers, real charred wood, fine texture on the stone, crisp detail, high dynamic range. No sun, no moon, no torches, no new light sources.

Figures: natural white linen cloth with real folds, natural skin on hands and bare feet only. Every figure stays turned exactly as in the render; faces stay soft and featureless. Priests are barefoot, in plain white linen ankle-length tunics and close white linen turbans with the hair hidden. Keep every sash exactly as it is in the render - same place, same width, same colours; do not add a sash and do not recolour one. Do not add any person.

Rules that must hold: no blood, no red stains and no red liquid anywhere (the thin red line around the middle of the altar is a painted line and stays exactly as it is). The altar ramp is a smooth inclined plane with NO steps. The altar horns stay plain square blocks. Any lampstand has exactly seven lamps on ROUND curved branches, three on each side of a central shaft, exactly as in the render. No statues, no animal, human or angel figures, no modern objects, no text, no captions, no watermark, no borders. Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.

Shot-specific: We are standing on the flat top of the great altar, at night. The whole floor of the picture is the altar top: whole rough fieldstones set in lime and whitewashed - pale, matt, slightly uneven. It is NOT cracked dry earth, not mud, not desert ground and not paving slabs. The large wood-pile at the right is the main altar fire: keep the logs and the fire bed exactly where they are and exactly as large as in the render, and paint living orange flames in place of the white glow - do not enlarge the fire and do not make it higher than the glow in the render. The tall pale shape above the fire is its smoke: one straight vertical column of soft pale smoke of the same width, rising straight up out of the frame - translucent smoke, not a solid pillar, not a stone column, not a cloud, not bending. The low rounded heap in front of the fire is the ash heap: a low mound of fine grey wood-ash resting on the altar top, same size and place - not a stone, not a dome, not a vessel, not a cushion, and not floating. The small separate pile of logs at the lower left is a small second wood-pile: same logs, same place, a low fire with small flames and glowing embers only. The small white cube at the edge of the altar is one of its plain square horns - keep it a plain cube. Nothing lies on the fire - only wood and flame. No people, no tools, no vessels, no animals. Behind the altar keep the dark walls and the dark gateway exactly as in the render.

Output aspect ratio 16:9, same framing as the render.
```

## 6. R01b – פסקת Shot-specific מתוקנת (T-1269)

הנוסח המלא של R01b נמצא ב-data/gemini_request_12-12_station5.md (שם תוקן במאגר). זו הפסקה המתוקנת בלבד, להחלפה בנוסח שבמסמך הדרייב של תחנה 5. השינוי: הגוף שבעומק ההיכל נקרא בשמו – מזבח הקטורת של זהב – במקום "golden block", כדי שהמחולל לא יפרשו ככיסא. **מקור:** רמב"ם בית הבחירה ג,יז (בהיכל שלחן, מנורה ומזבח הקטורת בלבד); ז,ו (אין ישיבה בעזרה). ב-TF_11_shaar_heichal_a (נכשל על מצב הנרות, ולכן אינו מקור להפקה) רואים בבירור מה עומד בפתח: מנורה, מזבח הזהב, שלחן לחם הפנים והפרוכת.

```
Shot-specific: The small object standing on the porch floor beside the Sanctuary doorway is a small plain TABLE - a solid rectangular table of exactly the size and place it has in the render, of marble or gold as the render shows; it is not a stool and not wooden. There is NO chair anywhere: inside the dark Sanctuary doorway keep only what the render shows: the small object standing deep inside on the centre line is the small golden incense altar - a plain square golden altar, solid down to the floor, deep in shadow, exactly the size and place it has in the render; it is not furniture - no legs, no backrest, no seat, nothing on it and no smoke rising from it. The whole flat facade on both sides of the opening is polished gold plating. The tall opening has no doors. Above the Sanctuary doorway keep the golden vine and the cedar trellis exactly as in the render. Golden light may fall through the opening onto the marble floor. Do not turn any priest toward the camera.
```

---

## פריימים שאינם ראויים כמקור – משימות לסוכן א (T-1289)

| פריים | visual_qa | למה אינו ראוי | מה לתקן | מקור |
|---|---|---|---|---|
| TF_05_trumat_hadeshen_a | עבר (אזהרה: 1.0% שרוף) | נושא השוט – תרומת הדשן – אינו בפריים: הכהן עומד רחוק מן האש, בקצה גג המזבח, **בלי מחתה**; עמוד העשן הוא גליל לבן אטום שממלא את מרכז הפריים העליון; האש כתם לבן שרוף; התפוח נראה ככיפת אבן מרחפת (הצל מנותק ממנו); הפריים בהיר (175) אף שהמעשה בלילה לאור המערכה בלבד | כהן ליד המערכה ובידו מחתת כסף; עמוד עשן נפחי ושקוף; להבה במקום כתם לבן; תפוח של אפר מונח על הגג; חשיפה של לילה | תמיד א,ד; ב,ב; ויקרא ו,ג |
| TF_09_barkai_a | עבר | **שיער חום נראה מתחת למצנפת** בעורף הכהן; הכהן חתוך בתחתית הפריים (רק ראש וכתפיים); ההר שממול כהה ומכוסה כדורים זהובים וקוביות – נוף ארעי שהמחולל יחליף בעיר ובבניינים בלי מקור; חפץ משולש צף בפינה השמאלית העליונה | מצנפת שמכסה את כל השיער; מסגור שבו הכהן נראה לפחות עד המותניים, מגבו; נוף מזרח פשוט (רכס הר הזיתים, שמים מאירים) בלי גופים ארעיים; להסיר את החפץ הצף | תמיד ג,ב; יומא ג,א; מצנפת – רמב"ם כלי המקדש ח,ב |
| TF_18_machta_a | עבר | נושא השוט – המחתה – אינו בפריים: הכהן זעיר בקצה הימני, על מעלות האולם ולא על המזבח, ואין מחתה נראית; יותר ממחצית הפריים גג מזבח ריק, שנראה כאדמה סדוקה; האש במערכה הקטנה כמעט כבויה | כהן בראש המזבח ליד המערכה הקטנה ובידו מחתת כסף, בשליש הפריים; מצלמה קרובה יותר; גחלים לוחשות במערכה. הטוב שבפריים: המערכה הקטנה, שתי קערות הכסף שלידה (ספלי הנסכים? – סוכה ד,ט, לאימות הבודק) והקרן לפני חזית הזהב – כדאי לשמור | תמיד ה,ה |
| TF_11_shaar_heichal_a | **נכשל** | נרות המנורה מוסתרים וכבויים (lamps_state=before) – הבדיקה לא הוקלה. לעין: הקומפוזיציה טובה (שלחן באולם, פתח ההיכל, מנורה, מזבח הזהב, שלחן לחם הפנים, פרוכת), אבל כהן חתוך ממלא את רבע הפריים הימני | T-1271 (מצב נרות לפי שעת השוט); להזיז את הכהן פנימה או להוציאו | תמיד ג,ט; רמב"ם בית הבחירה ג,ז |

## אפקטים לבנייה במודל (עיקרון ה-VR – לסוכן א, T-1290)

המודל ב-Blender הוא מקור האמת: כל מה שהנוסחים שכאן מבקשים מן המחולל להוסיף או לתקן נרשם כמשימה למודל, כדי שהתמונה הצבועה, הפריים הנע והסיור ב-VR יתאימו. חומרים סטנדרטיים (Principled), בלי לחסום ייצוא GLB; לרשום פוליגונים וגודל מרקם. ממשיך את הטבלאות של תחנה 4 (T-1214) ותחנה 5 (1–10). נראה בעין ב-v79: אפקט 1 (זהב בחזית האולם) ואפקט 2 (נחושת בכיור) – **בוצעו** ונקראים היטב בפריימים הרחבים.

| # | אפקט לבנייה במודל | באיזה נוסח המחולל מתבקש להשלים | מקור |
|---|---|---|---|
| 11 | **עמוד עשן נפחי ושקוף גם מקרוב** – בתקריב על ראש המזבח הוא גליל לבן אטום בעל קצה חד | R22 (וגם TF_05) | אבות ה,ה |
| 12 | **להבות ממשיות על המערכה מקרוב** (גוון כתום, בלי שריפת פיקסלים) – כיום כתם לבן; ובמבט הרחב – להבה נראית מעל הגזירים | R18, R19, R22 | ויקרא ו,ו; תמיד ב,ד |
| 13 | **התפוח** – חומר אפר אפור, מונח על גג המזבח (כיום כיפה חלקה שנראית מרחפת) | R22 | תמיד ב,ב |
| 14 | **גג המזבח** – אבנים שלמות מסוידות; המרקם הנוכחי נקרא מקרוב כאדמה סדוקה | R22 | דברים כז,ו; מידות ג,ד (M032) |
| 15 | **לחם הפנים** – חומר לחם אפוי בהיר (כיום חום כהה כעץ) | R20 | ויקרא כד,ה; מנחות צד,ב |
| 16 | **שלהבות נרות המנורה** – גדולות מעט, עם הילה רכה; נר שלא הוטב – שלהבת קטנה בבירור | R20, R21 | תמיד ג,ט; רמב"ם בית הבחירה ג,ז |
| 17 | **עמוד העשן במבט הרחב** – בהיר ורחב מעט יותר, כדי שייקרא כעמוד (כיום קו אפור דק) | R18, R19 | אבות ה,ה |
| 18 | **אופק ונוף** – הפס הכחול באופק נראה כים; גופים ארעיים מעל כותל העזרה ובהר שממזרח | R19 (וגם TF_09) | תמיד ג,ב |
| 19 | **גג שטוח גדול בקצה ימין של V79_azara_rachav_se_b** – משטח בז' חלק בלי חומר; לתת לו חומר (או להוציאו מן הפריים) | R19 | טכני |
| 20 | **מחתת כסף ביד הכהן** בשוטי תרומת הדשן והמחתה | TF_05, TF_18 (לא בבקשה) | תמיד א,ד; ה,ה |
| 21 | **מצנפת שמכסה את כל השיער** בכל דמויות הכהנים (ב-TF_09 נראה שיער בעורף) | – | רמב"ם כלי המקדש ח,ב |
| 22 | **רצפת ההיכל** – במודל אבן חומה מרוצפת; להכרעת הבודק אם כך נכון, ואז לתת לה חומר ברור | R20, R21 ("keep the floor as the render shows it") | מידות ד,א (M064) – לבדיקה |

## נוסח קצר (אם Gemini מסרב לנוסח הארוך)

מדביקים אותו עם אותו רינדור, ומוסיפים בסופו את פסקת "Shot-specific" של השוט.

```
Repaint the attached 3D model render as a vivid, powerful, ultra-photorealistic photograph. Keep exactly the same camera, composition, geometry, proportions and the position and size of every structure, object and figure; change only surface realism and light. Add nothing and remove nothing: no beams, no columns, no cornices, no furniture, no statues, no reliefs, no beards, no faces, no extra people, no clouds that are not in the render. Change no material: gold stays gold, copper stays copper (no gold on copper), marble stays marble; the flat porch facade is polished gold plating. The altar ramp is smooth with no steps; priests are barefoot in white linen, turned exactly as in the render, with featureless faces; no blood; the lampstand has exactly seven lamps on round curved branches; no text. Every figure has a head covering: priests the white linen turban, Levites and Israelites a simple plain cloth cap covering the whole scalp; no bare heads, no visible hair on top of the head. Keep the time of day of the render. Aspect ratio 16:9.
```

## בדיקה אחרי כל הפקה

(א) render_vs_gen_check – PASS (מבנה בלבד); (ב) אותו מספר דמויות, אותו מקום ואותו כיוון; אין אדם שנוסף; (ג) אין פנים מזוהות, אין זקן, אין שיער; יחפים; (ד) אין דם ואין אדום חדש מלבד חוט הסקרא והאש; (ה) כבש חלק בלי מדרגות; קרנות מרובעות; (ו) **מנורה: לספור – קנה אמצעי ושישה קנים עגולים, שבעה נרות**; ב-R21 – חמש שלהבות מלאות ושתיים קטנות; (ז) **חזית האולם זהב; הכיור נחושת; המזבח לבן**; (ח) אין קורות, עמודים, כרכובים, חלונות, תבליטים, רהיטים, פסלים או כלים שאינם ברינדור; על הפרוכת אין דמויות; (ט) ב-R19 ו-R22 – שלוש מערכות ב-R19, שתיים ב-R22, בלי אש נוספת ובלי דבר על האש; (י) זמן היום כמו ברינדור (R22 – לילה; R20, R21 – פנים ההיכל בלי אור יום); (יא) הבודק ההלכתי.

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
