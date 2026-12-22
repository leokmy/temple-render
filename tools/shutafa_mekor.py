"""קטע מקור של 12 שניות לכלי עריכת וידאו: כל הבית מרחוק, ירידה לשער ניקנור, עלייה במעלות. מהירות רציפה, בלי קפיצות. המודל לא משתנה.
WORK=... python3 tools/shutafa_mekor.py W H S STEP shard shards out"""
import sys;sys.dont_write_bytecode=True
from shutafa_video_nikanor import *
FPS,DUR=24,12.0;N=int(FPS*DUR)
T1,X1,X2=7.0,-8.0,-25.5                      # סוף המעוף; תחילת ההליכה; סוף, בראש המעלות
xs=np.linspace(X1,X2,2001);eye=np.array([sum(fl(x+d*.12) for d in range(-9,10))/19 for x in xs])+3.2
arc=np.concatenate([[0],np.cumsum(np.hypot(np.diff(xs),np.diff(eye)))]);STOP=1.6;VW=arc[-1]/(DUR-T1-STOP/2)
P0,V0=np.array([172,-62,64.]),np.array([-16,3.,-1.5]);P1,W1=np.array([X1,45,eye[0]]),np.array([-VW,0,0])
def pos(t):
    if t<T1:   # עקומה ממעלה חמישית: מקום, מהירות ותאוצה רציפים
        u=t/T1;a,v,b,w=P0,V0*T1,P1,W1*T1;d=b-a
        return a+v*u+(10*d-6*v-4*w)*u**3+(-15*d+8*v+7*w)*u**4+(6*d-3*v-3*w)*u**5
    q=t-T1;D=DUR-T1;l=VW*q if q<=D-STOP else arc[-1]-VW*(D-q)**2/(2*STOP);x=float(np.interp(l,arc,xs));return np.array([x,45,float(np.interp(-x,-xs,eye))])
S5=lambda u:(lambda u:u*u*u*(u*(6*u-15)+10))(min(1,max(0,u)))
def cam_at(cam,t):
    p=pos(t);cam.location=p;k=S5(t/(T1+1));aim=np.array([-95*(1-k)+-60*k,45.,0]);d=Vector((aim[0]-p[0],aim[1]-p[1],0));cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    cam.data.angle=math.radians(48+24*k);cam.data.shift_y=-.02+.255*S5(t/6.6)-.045*S5((t-6.6)/3.6)   # קודם כל הבית, אחר כך השער במלואו, ובסוף המבט פנימה
def setup():
    sc,cam=load();apply2(NEAR);close_up();c=sc.cycles;c.use_adaptive_sampling=False;c.max_bounces=5;c.diffuse_bounces=3;c.glossy_bounces=4;c.volume_bounces=0;c.volume_biased=True;c.volume_step_rate=4;c.volume_max_steps=48;   # עשן ואש בחישוב מהיר: פי שלושה
    sc.render.use_persistent_data=True;return sc,cam
def one(sc,cam,i,out,w,h,s,ext='jpg'):
    t=i/FPS;cam_at(cam,t);smoke_time(t);sc.cycles.seed=7+i;p=f'{out}/{i:04d}.png';render(sc,p,w,h,s)
    im=phone(np.asarray(Image.open(p).convert('RGB')));im.save(p) if ext=='png' else (im.save(p[:-3]+'jpg',quality=97,subsampling=0),os.remove(p))
if __name__=='__main__':
    w,h,s,step,shard,shards=map(int,sys.argv[1:7]);out=sys.argv[7];os.makedirs(out,exist_ok=True);sc,cam=setup()
    for i in list(range(0,N,step))[shard::shards]:
        if os.path.exists(f'{out}/{i:04d}.jpg'):continue
        t0=time.time();one(sc,cam,i,out,w,h,s);print('FRAME',i,round(time.time()-t0),flush=True)
