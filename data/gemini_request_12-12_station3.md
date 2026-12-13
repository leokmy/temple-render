# בקשה ל-Gemini – סבב תחנה 3 (12.12.2026): K68b מתוקן, K65b, K69

> **כלל מחייב – כיסוי ראש (החלטת מיכאל, 13.12.2026; עודכן בסבב תחנה 9):** "כולם על כיסויי ראש כיפות וכדו'". אין להפיק ואין להעביר תמונה שיש בה דמות גלוית ראש. כהנים – מצנפת פשתן לבנה; לויים וישראלים – כיסוי ראש פשוט של בד המכסה את כל הקרקפת. בקובץ הזה הנוסחים הם מטקסט בלבד ואין בהם פסקת "Rules that must hold" – **מי שמפיק מהם מדביק את השורה הבאה בסוף הנוסח**:
>
> `Head coverings: EVERY figure has a head covering - priests wear the white linen mitznefet (turban); Levites and Israelites wear a simple plain cloth head covering / cap that covers the whole scalp, in a natural tan, brown or grey cloth - never white and never wrapped like the priests' turban; no bare heads and no visible hair on top of any head. If a figure in the render is bare-headed, paint a simple plain cloth cap on his head - this is the only change to a figure that is allowed.`

הוכן על ידי סוכן ה (במאי התמונות). מחליף את המסמך מ-10.12 (דרייב 01, 1HbH-pbiFupMKgm5RyD-mPFwtvFeiHd3dnZSEAc3_g6A), שהבודק ההלכתי עיכב בו משפט אחד (T-1155). הנוסחים מוכנים להדבקה ב-Gemini (מודל תמונה). את התוצאות שומרים בדרייב בלבד (תיקייה 04) – **לא במאגר**. כל מידה מ-data/measures.json (המזהה בסוגריים).

## מה תוקן לעומת 10.12 (T-1155)

- **K68b – המעלות בתוך 22 האמות.** בנוסח הקודם: "רצפה ישרה ברוחב 22 אמות בין המזבח למעלות האולם" – כך יצא המרחק מן המזבח לאולם גדול מ-22. מידות ג,ו: "בין האולם ולמזבח, עשרים ושתים אמה. ושתים עשרה מעלות היו שם". עכשיו: מן המזבח עד כותל האולם 22 אמה בסך הכול (M038), ושתים עשרה המעלות בתוכן.
- **חלוקת 22 האמות – כרמב"ם, כמו במודל:** 16 אמות רצפה ישרה (M144) ואחריהן 12 מעלות, רום כל מעלה חצי אמה ושלחה חצי אמה – 6 אמות עומק ו-6 אמות גובה (M039, M040; רמב"ם בית הבחירה ו,ד; ה,יב). דעה אחרת, שאינה במודל: המשנה כנוסח הברטנורא – שלח אמה ורובדים, 19 אמות מעלות ו-3 רצפה (M133, M134). **לבודק:** במשימה T-1155 נכתב "שרובו מעלות" – זה מתאים לדעה האחרת; הנוסח כאן הולך אחר measures.json (הכרעת data/decision_t500.md).
- **ציטוט מידות ד,א קוצר** ל-17 מילים (היה ארוך מ-25).
- **נוסח הפנורמה של K68b נכתב במלואו** (בלי "להדביק כאן").
- **K69 – חדש:** לשכת הגזית, קריאת שמע (תחנה 17 ב-data/avoda_path.json) – התחנה היחידה במסלול שאין לה תמונה כלל ב-data/gpt_keyframes_review.md.

## תיקוני תחנה 4 (T-1191, 12.12.2026 בלילה) – לפי הערות הבודק ההלכתי

- **K68b – נוסף משפט על הכיור** בשני הנוסחים (16:9 ופנורמה): בין האולם למזבח, משוך לדרום (שמאל), לא על הציר ולא מול הפתח; נחושת, בלי דמויות חיות. מקור: מידות ג,ו ("הכיור היה בין האולם ולמזבח, ומשוך כלפי הדרום"); M101 (מיקום), M102 (מידות הכיור – החלטת עיצוב, אין מקור; לכן בנוסח רק "כקומת אדם"); שמות ל,יח (נחושת).
- **K69 – נמחק "or lightly raised"** ונוסף "Nobody raises his hands", שלא ייראה כנשיאת כפיים (תמיד ה,א – קריאת שמע בלשכת הגזית; ברכת כהנים – על מעלות האולם, תמיד ז,ב).
- התמונות שהופקו בערב 12.12 (K68b ×4, K65b ×3, K69) הופקו **בנוסח שלפני התיקון** – ראה data/gpt_keyframes_review.md, "סבב תחנה 4". הפקה חוזרת של K68b ושל K69 – בנוסח המתוקן שכאן, או בשיטת "מן הרינדור" (data/gemini_request_12-12_station4.md).

## כללים לכל התמונות (כתובים במפורש בכל נוסח)

- כהנים יחפים, בבגדי פשתן לבנים (כתונת, מצנפת, אבנט), מגבם או רחוקים, בלי פנים מזוהות; קומת כהן 3.5 אמות.
- אין דם ואין שחיטה. אין פסלי חיות ואין דמויות מגולפות. אין מבנים מודרניים.
- מזבח – כבש חלק בלי מדרגות. מנורה (אם בפריים) – 7 נרות, 3+1+3, קנים עגולים.
- פנורמה – equirectangular מלא, 360 על 180 מעלות, ביחס 2:1 בדיוק.

---

## 1. K68b – עמוד העשן: המזבח לפני האולם (מתוקן)

שמות קבצים: `GEMINI_K68b_amud_heashan_16x9.png` ; `GEMINI_K68b_amud_heashan_pano_2x1.png`

מקור: אבות ה,ה ("ולא נצחה הרוח את עמוד העשן"); מידות ג,ו ("בין האולם ולמזבח, עשרים ושתים אמה. ושתים עשרה מעלות היו שם"); מידות ה,א; רמב"ם בית הבחירה ה,יב; ו,ד; מידות ג,א (המזבח 32 על 32); רמב"ם בית הבחירה ב,ה (גובה המזבח 10); מידות ג,ג (הכבש 32 על 16, בדרום); מידות ד,ו–ז (האולם 100 על 100); מידות ג,ז (פתח האולם 40 על 20).

מידות: M021 (מזבח 32), M030 (גובה 10), M033 (רוחב הכבש 16), M034 (אורך הכבש 32), M038 (בין האולם ולמזבח 22), M039 (עומק המעלות 6), M040 (גובה המעלות 6), M144 (רצפה ישרה 16), M043 (פתח האולם 40), M132 (רוחבו 20), M047 (רוחב האולם 100).

### נוסח להדבקה (16:9)

```
Photorealistic cinematic wide shot, 16:9, clear early morning light. The inner court of the Second Temple in Jerusalem, camera at standing eye level in the east of the court on the central east-west axis, looking due west.

LAYOUT AND SCALE ARE CRUCIAL: exactly in the centre of the frame, on the axis, stands the great stone altar, DIRECTLY IN FRONT OF the Temple porch (Ulam) – not beside it. Behind the altar, also centred on the same axis, rises the flat square golden facade of the porch.

The porch facade is a huge flat square, 100 cubits wide and 100 cubits high, gold-plated, with one tall rectangular opening in its centre, 40 cubits high and 20 wide (2:1), with no doors. The opening stands at the top of a flight of twelve steps.

The altar is LOW AND WIDE compared with the porch: a square block of smooth whitewashed stones, 32 cubits wide and only 10 cubits high – its height is ONE TENTH of the porch's height and its width about one third of the porch's width, so the whole altar fits well inside the width of the facade behind it. Four small square horns on its top corners; a thin red line around its middle.

THE ALTAR IS CLOSE TO THE PORCH: the whole distance from the west side of the altar to the porch wall is only 22 cubits – about two thirds of the altar's own width. THE TWELVE STEPS ARE INSIDE THESE 22 CUBITS, NOT ADDED TO THEM: first 16 cubits of level stone pavement (half the altar's width), then twelve low steps, each half a cubit high and half a cubit deep, filling the last 6 cubits right up to the porch wall and rising 6 cubits in all. No extra terrace, landing or open space between the top step and the porch wall. The gap between altar and porch must look clearly narrower than the altar itself.

On the LEFT (south) side of the altar a long smooth stone RAMP rises to its top: 32 cubits long, 16 cubits wide (half the altar's width), a plain inclined plane with NO STEPS.

In the gap between the altar and the porch, but shifted to the LEFT (south) off the central axis, so that it does not stand in front of the porch opening, stands one bronze laver: a plain round copper basin on a plain round base, about as tall as a man, with plain small spouts – no animal figures, no lion feet, no animal-head taps.

From the fire on top of the altar a single narrow column of pale smoke rises PERFECTLY STRAIGHT AND VERTICAL, like a pillar, high above the porch roof into a clear sky; it does not bend or drift although a light wind moves the edges of the priests' garments.

A few priests far away, small, seen from behind or too distant for any face: barefoot, white linen tunics to the ankles, white linen turbans, woven sashes striped blue, purple and crimson (a priest is 3.5 cubits tall – about one third of the altar's height). No recognizable faces.

Plain stone court walls with a flat top, no battlements, no crenellations. If a lampstand is visible anywhere it has exactly seven lamps, three branches on each side of a central shaft, with round curved branches. No animals, no blood, no slaughter, no statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no watermark.
```

### נוסח להדבקה (פנורמה 2:1, מלאה)

```
Full equirectangular 360 x 180 degree panorama, aspect ratio exactly 2:1, covering the whole sphere from zenith to nadir, seamless left-right wrap, level horizon at mid-height, no black bars, no fisheye circle. Photorealistic, clear early morning light. Viewpoint: standing eye level in the east part of the inner court of the Second Temple in Jerusalem, on the central east-west axis. The centre of the image looks due west.

LAYOUT AND SCALE ARE CRUCIAL: in the centre of the image, on the axis, stands the great stone altar, DIRECTLY IN FRONT OF the Temple porch (Ulam) – not beside it. Behind the altar, centred on the same axis, rises the flat square golden facade of the porch.

The porch facade is a huge flat square, 100 cubits wide and 100 cubits high, gold-plated, with one tall rectangular opening in its centre, 40 cubits high and 20 wide (2:1), with no doors. The opening stands at the top of a flight of twelve steps.

The altar is LOW AND WIDE compared with the porch: a square block of smooth whitewashed stones, 32 cubits wide and only 10 cubits high – its height is ONE TENTH of the porch's height and its width about one third of the porch's width. Four small square horns on its top corners; a thin red line around its middle.

THE ALTAR IS CLOSE TO THE PORCH: the whole distance from the west side of the altar to the porch wall is only 22 cubits – about two thirds of the altar's own width. THE TWELVE STEPS ARE INSIDE THESE 22 CUBITS, NOT ADDED TO THEM: first 16 cubits of level stone pavement, then twelve low steps, each half a cubit high and half a cubit deep, filling the last 6 cubits right up to the porch wall and rising 6 cubits in all. No extra terrace or open space between the top step and the porch wall.

On the LEFT (south) side of the altar a long smooth stone RAMP rises to its top: 32 cubits long, 16 cubits wide, a plain inclined plane with NO STEPS.

In the gap between the altar and the porch, but shifted to the LEFT (south) off the central axis, so that it does not stand in front of the porch opening, stands one bronze laver: a plain round copper basin on a plain round base, about as tall as a man, with plain small spouts – no animal figures, no lion feet, no animal-head taps.

From the fire on top of the altar a single narrow column of pale smoke rises PERFECTLY STRAIGHT AND VERTICAL, like a pillar, high above the porch roof into a clear sky.

To the left and right (south and north) the plain stone court walls with a flat top, no battlements, with tall rectangular gates, each 20 cubits high and 10 wide. Behind the viewer (the two side edges of the image) the east gate of the court. Open sky above, stone pavement below the viewer. No people near the camera.

A few priests far away near the altar, small, seen from behind or too distant for any face: barefoot, white linen tunics to the ankles, white linen turbans, woven sashes striped blue, purple and crimson (a priest is 3.5 cubits tall – about one third of the altar's height). No recognizable faces.

If a lampstand is visible anywhere it has exactly seven lamps, three branches on each side of a central shaft, with round curved branches. No animals, no blood, no slaughter, no statues, no animal figures, no carved human or angel figures, no modern buildings, no modern objects, no text, no watermark.
```

בדיקה אחרי ההפקה: (א) המזבח בציר האולם ובתוך רוחבו; (ב) גובה המזבח כעשירית מגובה האולם; (ג) **הרווח בין המזבח לכותל האולם, כולל המעלות, צר מרוחב המזבח (22 מול 32), והמעלות צמודות לכותל האולם**; (ד) הכבש בשמאל (דרום), חלק, ברוחב חצי המזבח; (ה) עמוד העשן אנכי (נטייה עד 2 מעלות); (ה2) הכיור בין המזבח לאולם, משמאל לציר (דרום), בלי דמויות חיות; (ו) אין פנים מזוהות, אין דם, אין שיני חומה; (ז) בפנורמה – יחס 2:1 בדיוק, כיסוי מלא, התפר מתחבר.

---

## 2. K65b – שני זוגות הדלתות של פתח ההיכל (עבר אצל הבודק; רק הציטוט קוצר)

שם קובץ: `GEMINI_K65b_arba_delatot_16x9.png`

מקור: מידות ד,א ("פתחו של היכל, גבהו עשרים אמה ורחבו עשר אמות. וארבע דלתות היו לו, שתים בפנים ושתים בחוץ"); רמב"ם בית הבחירה ד,ז. מידות: M130 (גובה 20), M131 (רוחב 10), M052 (עובי הכותל 6).

### נוסח להדבקה (16:9)

```
Photorealistic cinematic still, 16:9, soft golden dawn light. Interior of the entrance hall (Ulam) of the Second Temple in Jerusalem, camera low near the floor, looking straight west at the great doorway of the Sanctuary (Heichal).

SCALE IS CRUCIAL: the doorway is a plain tall rectangle exactly TWICE AS TALL AS IT IS WIDE (20 cubits high, 10 cubits wide; height-to-width ratio 2:1). One single priest stands right at the threshold, in the plane of the doorway, seen from behind; the doorway is about SIX TIMES his height (he is 3.5 cubits tall, the doorway 20), so he looks very small, reaching only one sixth of the opening's height.

The wall is thick: the passage through the doorway is short, only 6 cubits deep (less than twice the priest's height, about one third of the doorway's height) – NOT a long corridor.

FOUR DOORS, two pairs of tall gold-plated door leaves, all fully open: the OUTER pair is hinged at the outer edge of the wall and swings INWARD into the passage, each leaf lying flat against a side wall of the passage and covering the thickness of the wall; the INNER pair is hinged at the inner edge of the wall and swings further inward into the Sanctuary room, each leaf lying flat against the inner face of the wall behind it. No door leaf opens outward toward the camera; no door leaf lies on the wall facing the camera.

Beyond the doorway: the dim golden interior of the Sanctuary, plain gold-plated walls. If the lampstand is visible inside, it has exactly seven lamps, three branches on each side of a central shaft, with round curved branches.

The priest: barefoot, white linen tunic to the ankles, white linen turban, a long woven sash striped blue, purple and crimson; seen strictly from behind, face not visible.

Polished white marble and gold, plain geometric ornament only. No statues, no animal figures, no carved human or angel figures, no blood, no slaughter, no altar steps, no modern buildings, no modern objects, no text, no watermark.
```

בדיקה אחרי ההפקה: (א) גובה הפתח חלקי רוחבו בין 1.9 ל-2.1; (ב) גובה הפתח חלקי קומת הכהן בין 5 ל-6; (ג) עומק המעבר כשליש מגובה הפתח; (ד) שום כנף אינה נפתחת החוצה אל האולם; (ה) הכהן יחף, מגבו.

---

## 3. K69 – לשכת הגזית: "קראו עשרת הדברים, שמע" (חדש)

שם קובץ: `GEMINI_K69_kriat_shema_16x9.png`

מקור: תמיד ה,א ("אמר להם הממנה, ברכו ברכה אחת, והן ברכו. קראו עשרת הדברים, שמע, והיה אם שמע, ויאמר"); רמב"ם תמידין ומוספין ו,ד; יומא כה,א (לשכת הגזית – חציה בקודש וחציה בחול, ופתחים היו לה; M137). ללשכה אין מידות במקורות (M126) – לכן אין בנוסח מידות של החדר; המידה היחידה היא קומת הכהן, 3.5 אמות. מקומה במסלול: תחנה 17, אחרי "האברים על הכבש" ולפני המחתה.

### נוסח להדבקה (16:9)

```
Photorealistic cinematic still, 16:9, soft morning daylight. Interior of the Chamber of Hewn Stone in the Second Temple in Jerusalem: a large plain hall built of big, smooth, squared limestone blocks, a stone floor, a flat timber ceiling, no furniture. Daylight enters from one tall plain doorway on the far side and falls across the floor.

A group of about twelve priests stands together in the middle of the hall, all SEEN FROM BEHIND, facing away from the camera toward one priest (the appointed officer) who stands a few steps in front of them, also turned away or too far and too shadowed for any face. They stand upright and still, hands at their sides, reciting together. Nobody raises his hands. Nobody sits, nobody kneels. No scrolls, no books, no objects in their hands.

Every priest: barefoot on the stone floor, white linen tunic to the ankles, white linen turban, a long woven sash striped blue, purple and crimson. No recognizable faces anywhere in the frame. A priest is 3.5 cubits tall; the doorway is far taller than the men.

Plain stone only: no carvings, no statues, no animal figures, no human or angel figures. No blood, no slaughter, no animals. No altar in this room; if an altar is seen through the doorway it has a smooth ramp and NO STEPS. No lampstand in this room; if one is seen anywhere it has exactly seven lamps, three branches on each side of a central shaft, with round curved branches. No modern buildings, no modern objects, no text, no watermark.
```

בדיקה אחרי ההפקה: (א) כל הכהנים מגבם או רחוקים – אין פנים מזוהות; (ב) יחפים, פשתן לבן, מצנפת, אבנט; (ג) עומדים – לא יושבים ולא כורעים; (ד) אין ספר או מגילה בידיהם; (ד2) אין ידיים מורמות; (ה) אבני גזית חלקות, בלי עיטור דמויות.

---

הערה: התמונות אינן נכנסות למאגר הציבורי – לדרייב בלבד (תיקייה 04).
