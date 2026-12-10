# (היסטוריה) T-030 v12 / T-091 (round 21): EVERY model shot of the trailer re-rendered from model v21 (r091.py): three maarachot, east opening,
# ash tapuach, avnet in four equal stripes, 12 kohanim 3.5 amot; exposure corrected (T-078 finding: scene was ~4 stops over, milky white).
# r21b (checker re-check): window 40.5 = ULAM_full (whole ulam opening, sill to lintel); window 15.5 without title until the duchan steps are modelled.
# Replacing every shot also removes the black corner triangles of the old v10 frames (T-092). Hero (malteraot), GPT intro/outro and audio: as v11.
# build_trailer.py – מרכיב טריילר מפריימי החווה, מעל טריילר בסיס (עם הפסקול והפתיחה/סיום של GPT).
# שימוש: python3 tools/build_trailer.py --frames <תיקיית פריימים> --base <טריילר קודם.mp4> --out <טריילר חדש.mp4>
#        [--fonts work/fonts] [--lut work/temple_film.cube] [--shots shots/trailer_v13_titles.json]
# גופני BA Vilna (פרטיים, לא במאגר): vilna-medium.ttf, vilna-regular.otf בתיקיית --fonts. ריווח 0.2.
# מקור: trailer12.py (סבב 21), הוכלל לשימוש קבוע.
import argparse
ap=argparse.ArgumentParser(); ap.add_argument('--frames'); ap.add_argument('--base'); ap.add_argument('--out')
ap.add_argument('--fonts',default='work/fonts'); ap.add_argument('--lut',default='work/temple_film.cube'); ap.add_argument('--shots',default='shots/trailer_v13_titles.json')
# T-463 (סוכן א, לילה כב): --live <json> – חלונות "חיים": במקום פריים סטטי/zoompan, קליפים של tools/still_to_motion.py
# (פרלקסה לפי עומק Blender/MiDaS, אש, גצים, עשן, קרניים, אבק, רעד, טשטוש תנועה) – הפורמט והכללים ב-tools/live_shot.py.
# הכותרות עדיין מ---shots. --live_cache: מטמון הקליפים (לפי מפתח של המפרט והמקור). דוח: <out>_live.json.
ap.add_argument('--live',default=None); ap.add_argument('--live_cache',default='work/live_cache')
# T-472 (סוכן א, לילה כג): --lens all – "עדשה ואוויר" (T-470) לכל קליפ חי (עם העומק שלו; "lens" בקובץ/בקליפ גובר);
# שוטי המנורה (menorah/hatava בשם הפריים) – protect=menorah אוטומטית (7 נרות בכל פריים); --report <json> – דוח הקליפים;
# קליפ שנכשל (נרות ≠ 7 או אדום רווי חדש) נשמר כ-.FAIL.mp4 ואינו נכנס (live_shot.build_slot).
ap.add_argument('--lens',default=None); ap.add_argument('--report',default=None)
A=ap.parse_args()
import subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R=A.frames; O=os.path.splitext(A.out)[0]+'_parts'; F=A.fonts; LUT=A.lut
os.makedirs(O,exist_ok=True); W,H=1280,720; FPS=25; SD=5.5
MED=F+'/vilna-medium.ttf'; REG=F+'/vilna-regular.otf'
def text_img(lines,path):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); out=[]
    for txt,font,size,alpha in lines:
        while True:
            f=ImageFont.truetype(font,size); trk=0.2*size
            ws=[d.textlength(ch,font=f,direction='rtl',features=['-kern']) for ch in txt]
            if sum(ws)+trk*(len(txt)-1)<=W-140 or size<=20: break
            size-=2
        out.append((txt,f,size,alpha,ws,trk))
    y0=H-60-sum(o[2]*1.5 for o in out)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for txt,f,size,alpha,ws,trk in out:
        x=W-60
        for ch,wd in zip(txt,ws):
            x-=wd; ds.text((x+2,y0+2),ch,font=f,fill=(0,0,0,int(200*alpha/255))); d.text((x,y0),ch,font=f,fill=(245,236,214,alpha)); x-=trk
        y0+=size*1.5
    sh=sh.filter(ImageFilter.GaussianBlur(3)); Image.alpha_composite(sh,im).save(path)
def run(c): subprocess.run(c,check=True)
def cap_img(txt,path,size=30):
    # כתובית משנה (T-479): BA Vilna Regular, ריווח 0.2, מימין למעלה, עם צל
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    f=ImageFont.truetype(REG,size); trk=0.2*size; x=W-60; y=56
    for ch in txt:
        wd=d.textlength(ch,font=f,direction='rtl',features=['-kern']); x-=wd
        ds.text((x+2,y+2),ch,font=f,fill=(0,0,0,200)); d.text((x,y),ch,font=f,fill=(245,236,214,235)); x-=trk
    Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)),im).save(path)
import json
# T-448/v28 (סוכן א, לילה כא): שוט יכול להיות גם אובייקט {"t0","image","move","fire","title","src"} – תמונה חיצונית
# (תמונת מפתח פוטוריאליסטית של GPT שנבדקה – data/gpt_keyframes_review.md; התמונה עצמה ב-work/, לא במאגר) עם תנועת מצלמה
# (in/out/up/left/right – דחיפה/משיכה/הרמה/הסטה עם האטה בקצוות, כמו tools/gpt_teaser.py), הבהוב אש לפי בחירה, גרעין ו-LUT.
RAW=json.load(open(A.shots,encoding='utf-8'))
NEW=[(x['t0'],None,None,x.get('title',''),x.get('src',''),x) if isinstance(x,dict) else tuple(x)+(None,) for x in RAW]
n=int(SD*FPS)
def gpt_shot(k,x):
    img=x['image']; mv=x.get('move','in'); e=f'(0.5-0.5*cos(PI*on/{n}))'
    z={'in':f'1.0+0.10*{e}','out':f'1.10-0.10*{e}'}.get(mv,'1.08')
    xx={'left':f'(iw-iw/zoom)*(0.85-0.7*{e})','right':f'(iw-iw/zoom)*(0.15+0.7*{e})'}.get(mv,'(iw-iw/zoom)/2')
    yy={'up':f'(ih-ih/zoom)*(0.9-0.8*{e})'}.get(mv,'(ih-ih/zoom)/2')
    flick=",eq=brightness='0.02*sin(2*PI*t*1.7)+0.012*sin(2*PI*t*4.3)'" if x.get('fire') else ''
    fc=(f"[0:v]scale={W*3}:-1,zoompan=z='{z}':x='{xx}':y='{yy}':d={n}:s={W}x{H}:fps={FPS}{flick},lut3d=file='{LUT}',noise=alls=6:allf=t,vignette=PI/5[v];"
        f'[1]format=rgba,fade=in:st=0.5:d=0.6:alpha=1,fade=out:st={SD-1.0}:d=0.6:alpha=1[t];[v][t]overlay,format=yuv420p')
    run(['ffmpeg','-nostdin','-v','error','-y','-loop','1','-i',img,'-loop','1','-i',O+f'/t{k}.png','-filter_complex',fc,'-t',str(SD),'-r',str(FPS),O+f'/n{k}.mp4'])
def seq_shot(k,x):
    # T-860 (סוכן א, לילה מא): שוט שהוא רצף פריימים אמיתי מן החווה (מסלול מצלמה מונפש) – {"t0","seq":"V68_path_%03d","n":96,"title","src"}
    # הפריימים מ---frames, נמתחים על כל אורך החלון (SD); LUT, גרעין ותמונת הכותרת כמו בשאר השוטים.
    nf=int(x.get('n',0)) or len([f for f in os.listdir(R) if f.startswith(x['seq'].split('%')[0]) and f.endswith('.jpg')])
    fr=nf/SD
    # T-1042 (סוכן א, לילה מז): "caption" – כתובית משנה (BA Vilna Regular) בראש המסך, מ-"cap_at" (ברירת מחדל 0.3) עד SD-0.3
    cap=[]
    if x.get('caption'): cap_img(x['caption'],O+f'/c{k}_s.png'); cap=['-loop','1','-i',O+f'/c{k}_s.png']
    ca=float(x.get('cap_at',0.3))
    fc=(f"[0:v]scale={W}:{H},fps={FPS},lut3d=file='{LUT}',noise=alls=5:allf=t,vignette=PI/5[v];"
        f'[1]format=rgba,fade=in:st=0.5:d=0.6:alpha=1,fade=out:st={SD-1.0}:d=0.6:alpha=1[t];[v][t]overlay'
        +(f'[b];[2]format=rgba,fade=in:st={ca:.2f}:d=0.4:alpha=1,fade=out:st={SD-0.7:.2f}:d=0.4:alpha=1[c];[b][c]overlay' if cap else '')+',format=yuv420p')
    run(['ffmpeg','-nostdin','-v','error','-y','-framerate',f'{fr:.4f}','-i',f"{R}/{x['seq']}.jpg",'-loop','1','-i',O+f'/t{k}.png',*cap,
         '-filter_complex',fc,'-t',str(SD),'-r',str(FPS),O+f'/n{k}.mp4'])
LIVE={}; LIVE_REP=[]
if A.live:
    import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import live_shot
    LV=live_shot.load_live(A.live); LIVE=live_shot.live_by_t0(LV)
def live_slot(k,spec):
    reps=live_shot.build_slot(spec,SD,O+f'/l{k}.mp4',R,LV['depth_dir'],LUT,A.live_cache,W,H,FPS,defaults={'lens':A.lens if A.lens is not None else LV.get('lens')})
    LIVE_REP.append({'t0':spec['t0'],'clips':reps})
    fc=f'[1]format=rgba,fade=in:st=0.5:d=0.6:alpha=1,fade=out:st={SD-1.0}:d=0.6:alpha=1[t];[0:v][t]overlay[b0]'
    caps=[]  # T-479: כתובית משנה לקליפ ("caption") – בראש המסך, רק בזמן הקליפ
    okc=[r for r in reps if r.get('ok',True)]   # T-472: רק הקליפים שנכנסו (קליפ FAIL הוצא)
    for j,(c,(a0,a1)) in enumerate(zip(okc,live_shot.clip_windows([{'w':r.get('dur',1)} for r in okc],SD))):
        if not c.get('caption'): continue
        cap_img(c['caption'],O+f'/c{k}_{j}.png'); caps.append((O+f'/c{k}_{j}.png',a0+0.3,a1-0.3))
    for i,(pth,a0,a1) in enumerate(caps):
        fc+=f';[{i+2}]format=rgba,fade=in:st={a0:.2f}:d=0.4:alpha=1,fade=out:st={a1-0.4:.2f}:d=0.4:alpha=1[c{i}];[b{i}][c{i}]overlay[b{i+1}]'
    fc+=f';[b{len(caps)}]format=yuv420p'
    run(['ffmpeg','-nostdin','-v','error','-y','-i',O+f'/l{k}.mp4','-loop','1','-i',O+f'/t{k}.png',*sum([['-loop','1','-i',c[0]] for c in caps],[]),
         '-filter_complex',fc,'-t',str(SD),'-r',str(FPS),O+f'/n{k}.mp4'])
for k,(t0,a,b,t,s,x) in enumerate(NEW):
    text_img([(t,MED,46,255),(s,REG,24,215)] if t else [],O+f'/t{k}.png')
    if round(float(t0),2) in LIVE: live_slot(k,LIVE[round(float(t0),2)]); continue
    if x is not None and x.get('seq'): seq_shot(k,x); continue
    if x is not None: gpt_shot(k,x); continue
    z=lambda inp,lab: f"[{inp}]lut3d=file='{LUT}',scale={W*2}:{H*2},zoompan=z='1.0+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}[{lab}]"
    fc=';'.join([z(0,'A'),z(1,'B'),f"[A][B]blend=all_expr='A*(1-min(1,max(0,(N/{n}-0.25)/0.5)))+B*min(1,max(0,(N/{n}-0.25)/0.5))'[v]",
                 f'[2]format=rgba,fade=in:st=0.5:d=0.6:alpha=1,fade=out:st={SD-1.0}:d=0.6:alpha=1[t]','[v][t]overlay,format=yuv420p'])
    run(['ffmpeg','-nostdin','-v','error','-y','-loop','1','-i',f'{R}/{a}.jpg','-loop','1','-i',f'{R}/{b}.jpg','-loop','1','-i',O+f'/t{k}.png',
         '-filter_complex',fc,'-t',str(SD),'-r',str(FPS),O+f'/n{k}.mp4'])
fc=[]; prev='0:v'
for k,(t0,*_) in enumerate(NEW):  # noqa
    fc.append(f'[{k+1}:v]format=rgba,fade=in:st=0:d=0.5:alpha=1,fade=out:st={SD-0.5}:d=0.5:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[o{k}]')
    fc.append(f'[{prev}][o{k}]overlay=eof_action=pass[v{k}]'); prev=f'v{k}'
run(['ffmpeg','-nostdin','-v','error','-y','-i',A.base,*sum([['-i',O+f'/n{k}.mp4'] for k in range(len(NEW))],[]),
     '-filter_complex',';'.join(fc)+f';[{prev}]format=yuv420p[vo]','-map','[vo]','-map','0:a','-c:v','libx264','-preset','veryfast','-crf','25',
     '-c:a','copy','-movflags','+faststart',A.out])
# T-991 (סוכן א, לילה מה): קול שער הגדול בטריילר – קליפ חי עם "sfx": "gate_gadol" מקבל את tools/gate_sound.py במקומו
# (מתחילת הקליפ + 0.2 ש' עד סוף החלון; ההלם לפני סוף החלון – G3). קליפ ש-gate_sound נכשל בו – הקובץ נשאר בלי הקול ונרשם בדוח.
SFX_REP=[]
if A.live:
    import gate_sound
    for k,(t0,*_) in enumerate(NEW):
        spec=LIVE.get(round(float(t0),2))
        if not spec: continue
        rep_k=next((r['clips'] for r in LIVE_REP if r['t0']==spec['t0']),[])
        okc=[(c,r) for c,r in zip(spec['clips'],rep_k) if r.get('ok',True)]
        for (c,r),(a0,a1) in zip(okc,live_shot.clip_windows([{'w':r.get('dur',1)} for c,r in okc],SD)):
            if c.get('sfx')!='gate_gadol': continue
            at=float(t0)+a0+float(c.get('sfx_lead',0.2)); end=float(t0)+SD
            tmp=os.path.splitext(A.out)[0]+'_gate.mp4'
            rep=gate_sound.apply_to_video(A.out,tmp,at,shot_end=end,shot=(float(t0)+a0,end),
                                          report=os.path.splitext(A.out)[0]+'_gate.json',panel_png=os.path.splitext(A.out)[0]+'_gate.png')
            if rep['checks']['fails']: os.remove(tmp)
            else: os.replace(tmp,A.out)
            SFX_REP.append(dict(clip=c['frame'],at=round(at,2),end=round(end,2),fails=rep['checks']['fails'],timeline=rep['timeline']))
            print('sfx gate_gadol',c['frame'],round(at,2),'FAIL '+', '.join(rep['checks']['fails']) if rep['checks']['fails'] else 'PASS',flush=True)
if A.live:
    miss=[t0 for t0,*_ in NEW if round(float(t0),2) not in LIVE]
    rp={'live':A.live,'lens':A.lens if A.lens is not None else LV.get('lens'),'slots':LIVE_REP,'static_slots':miss,
        'failed_clips':[r.get('fail_clip') for s in LIVE_REP for r in s['clips'] if not r.get('ok',True)],'sfx':SFX_REP}
    json.dump(rp,open(os.path.splitext(A.out)[0]+'_live.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    if A.report: json.dump(rp,open(A.report,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('live: %d חלונות חיים, %d סטטיים %s, קליפים שנכשלו והוצאו %d' % (len(LIVE_REP),len(miss),miss,len(rp['failed_clips'])))
print('OK',os.path.getsize(A.out))
