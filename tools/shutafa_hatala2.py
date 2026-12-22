"""הנחת תמונות על המודל לאורך כל הסרטון: צורה ותנועה מן המודל, מרקם מן התמונה, אור והשתקפות בדלתות מן המודל. python3 hatala2.py keys.json out frames"""
from shutafa_hatala import *
import shutafa_hatala as pj
CFG=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
FAR=5e4;K={}
def sky(X,I,P):
    s=I==0
    if s.any():
        A=P[[0,1,3]][:,:3];C=np.linalg.inv(A);cam=-C@P[[0,1,3],3];y,x=np.where(s);n=np.stack([(x+.5)/Wd*2-1,1-(y+.5)/H*2,np.ones(len(x))]);d=(C@n).T;X[s]=(cam+d*FAR).astype(np.float32)
    return X
BGI=[0]+idx('city__','ground_terrain','ground_ofek')
def rays(P):
    A=P[[0,1,3]][:,:3];C=np.linalg.inv(A);cam=-C@P[[0,1,3],3];X=(np.arange(Wd)+.5)/Wd*2-1;Y=1-(np.arange(H)+.5)/H*2;gx,gy=np.meshgrid(X,Y);d=np.stack([gx,gy,np.ones_like(gx)],-1)@C.T;return cam,d/np.linalg.norm(d[...,:2],axis=-1,keepdims=True)
RM=900.;HC=np.array([-50.,45.])
def bgmap(P,Q):   # עיר, הרים ואופק: מסך עגול רחוק סביב הבית. בתים נשארים זקופים, והאופק בגובהו האמיתי
    cam,d=rays(P);c=cam[:2]-HC;b=(c*d[...,:2]).sum(-1);t=-b+np.sqrt(b*b+RM**2-(c**2).sum());xy=cam[:2]+d[...,:2]*t[...,None]
    cq,_=rays(Q);r=np.linalg.norm(xy-cq[:2],axis=-1);el=d[...,2]*np.where(d[...,2]<0,t/r*0+r/t,1)   # היחס בין המרחקים: העיר גדלה כשמתקרבים
    return np.concatenate([xy,(cq[2]+el*r)[...,None]],-1).astype(np.float32),d[...,2]
def bgprep(q):    # הרקע לבדו: מה שהבניין הסתיר מושלם בשיקוף מן הצדדים; צבע השמיים נלמד מן התמונה
    h,w=q['S'].shape[:2];fg=~np.isin(q['I'],BGI);fg=box(fg.astype(np.float32),2)>0;S=np.stack([np.asarray(Image.fromarray(q['S'][...,c]).resize((Wd,H),3)) for c in range(3)],-1);F=S.copy()
    src=np.tile(np.arange(Wd),(H,1))
    for r in range(H):
        f=fg[r]
        if f.all():continue
        ed=np.flatnonzero(np.diff(np.r_[0,f.astype(int),0]));
        for a,b in zip(ed[::2],ed[1::2]):
            c=(a+b)//2;L=a>40;Rr=b<Wd-40
            if not(L or Rr):continue
            mid=(b if L and not Rr else a if Rr and not L else c)
            x=np.arange(a,b);n=b-a;lf=(x-a)%max(a,1);rt=(x-a)%max(Wd-b,1);src[r,a:b]=np.where(x<mid,lf,b+rt)
    F=np.take_along_axis(F,src[...,None].repeat(3,-1),1);q['F']=F
    el=rays(q['P'])[1][...,2];sk=(q['I']==0)&~fg&(el>.02);A=np.log(q['M'][sk]+.004);Y=np.log(S[sk]+.004);e=el[sk][:,None];q['G']=float(np.median(Y.mean(1)-1.12*A.mean(1)));print('sky',q['G'],flush=True)
def background(q,B,P):
    X,el=bgmap(P,q['P']);u,v,w=uv(X,q['P']);f_=lambda u:bil(q['F'],np.clip(u,0,1)*Wd,np.clip(v,0,1)*H);wl=ss(0,.04,u)[...,None];wr=ss(0,.04,1-u)[...,None];Fg=f_(u)*wl*wr+f_(u+.80)*(1-wl)+f_(u-.86)*(1-wr);l_=np.log(B+.004);y_=l_.mean(-1,keepdims=True);Sk=np.exp(y_*1.12+(l_-y_)*1.42+q['G']+.08)-.004
    k=ss(.035,.075,el)[...,None];return Fg*(1-k)+Sk*k
def get(tag):
    X,I,_=load(tag) if isinstance(tag,int) else tuple(np.load(f'pos/p{tag}{s}.npy') for s in('','i','i'));P=np.load(f'pos/c{tag:04d}.npy' if isinstance(tag,int) else f'pos/c{tag}.npy');return sky(X,I,P),I,P
def init():
    for c in CFG['keys']:
        X,I,P=get(c['pos']);e=edges(X,I);e=box(e.astype(np.float32),2)>0;m=I==0;far=box(m.astype(np.float32),8)
        e|=(m&(far<.999))   # ליד קו הרקיע: ההרים בתמונה אינם חופפים בדיוק
        q=dict(X=X,I=I,e=e,P=P,S=lin(Image.open(c['still']).convert('RGB')),M=lin(Image.open(c['model']).convert('RGB')),c=c);prep(q,c);K[c['name']]=q
        if c.get('bg'):bgprep(q)
TALE=idx('tale_tamid')
AZ=[];LOW=idx('bayit__','ezratKohanim__','mitbach__')
CONT=[(GOLD,1)]+[([k],0) for k in idx('mizbeach','bayit__','ulam__m_ffffff','duchan','azara__','sikra','chut','kevesh')]
STONE=[k+1 for k,n in enumerate(NM) if n.startswith(('maalot15__','nikanor__','azara__m_ffffff','en__','har__','hbwall','metzoraim','chel_','chel__'))]
def prep(q,c):
    for grp,off,st,r in ((STONE,CFG['stone'],.8,45),(idx('bayit__','heichalDoor__','ulam__m_ffffff'),c.get('shayish',[.24,.18,.0]),.9,30),(idx('mizbeach'),[-.04,-.06,-.07],.9,45),(idx('duchan'),[.05,.03,0],.9,30),([k for k in idx('malterah_') if 'nadbach' not in NM[k-1]],[-.15,-.32,-.45],.9,12)):   # אותו גוון בכל התמונות, ביחס לאור של המודל
        L=np.log(q['S']+.004);h,w=L.shape[:2];y=(np.arange(h)*H//h);x=(np.arange(w)*Wd//w);g=np.isin(q['I'][y][:,x],grp).astype(np.float32);d=np.clip(L-np.log(q['M'][y][:,x]+.004),-1.2,1.2);a,b=blur(d,g,r);d=a/np.maximum(b,1e-3)
        q['S']=np.where(g[...,None]>0,np.exp(L+st*(np.array(off,np.float32)-d))-.004,q['S']).astype(np.float32)
    L=np.log(q['S']+.004);h,w=L.shape[:2];y=(np.arange(h)*H//h);x=(np.arange(w)*Wd//w);I2=q['I'][y][:,x]
    if c.get('gold'):   # גוון זהב אחד לכל הסרטון: זה של המודל ליד השער. הבהירות המקומית נשארת מן התמונה
        g=np.isin(I2,GOLD).astype(np.float32);a,b=blur(L,g,28);low=a/np.maximum(b,1e-3);lum=low.mean(-1,keepdims=True);M=np.log(q['M'][y][:,x]+.004).mean(-1,keepdims=True);a,b=blur(M,g,28);ml=a/np.maximum(b,1e-3);T=np.array(CFG['hue'],np.float32);d=(T-(low-lum))*.9+(.5*ml-.42-lum);q['S']=np.where(g[...,None]>0,np.exp(L+d)-.004,q['S']).astype(np.float32)
    if c.get('door'):
        g=np.isin(I2,DOOR).astype(np.float32);Y=L.mean(-1,keepdims=True);a,b=blur(Y,g,16);q['D']=np.where(g[...,None]>0,np.clip(Y-a/np.maximum(b,1e-3),-.35,.35),0).astype(np.float32)
def clean_door(B,door):   # תחתית הדלת: ההשתקפות הכהה מתבהרת לנחושת נקייה
    if door.sum()<500:return B
    Y=B.mean(-1);m=np.median(Y[door]);col=np.median(B[door],0);col=col/col.mean();k=np.clip(1-Y/m,0,1)[...,None]**1.0;n=np.maximum(Y,m*np.exp(-.35*np.maximum(-np.log(np.maximum(Y,1e-4)/m),0)))[...,None]
    k=.55+.45*k;hue=(B/np.maximum(Y[...,None],1e-4))*(1-k)+col*k;return np.where(door[...,None],hue*n,B)
def smoke(i):
    a=np.asarray(Image.open(f'smk/{i:04d}.jpg')).astype(np.float32)/255;h=a.shape[0]//2;up=lambda q:np.stack([np.asarray(Image.fromarray(q[...,c]).resize((Wd,H),2)) for c in range(3)],-1);c,al=a[:h],a[h:]
    al=box(al,1);c=box(c,1);al=up(al)[...,:1];c=up(c);al=np.where(al<.02,0,al);return c,al
def over(O,c,al):  # עשן בהיר; אש כתומה נשארת כצבעה
    col=np.clip(c/np.maximum(al,.05),0,1);Y=col.mean(-1,keepdims=True);sat=np.clip((col[...,:1]-col[...,2:])*4,0,1);grey=np.clip(.62+.5*(Y-.5),.45,.85)*np.array([1,.99,.97],np.float32);col=(grey*(1-sat)+np.clip(col*1.25,0,1)*sat)**2.2
    al=al*.85;return O*(1-al)+col*al
def dn(a,f=4):h,w=a.shape[:2];return a.reshape(h//f,f,w//f,f,-1).mean((1,3))
def up(a):return np.stack([np.asarray(Image.fromarray(a[...,c].astype(np.float32)).resize((Wd,H),2)) for c in range(a.shape[-1])],-1)
def qblur(l,m,r):
    m=m[...,None].astype(np.float32);A,W_=dn(l*m),dn(m);R_=max(1,round(r/4))
    for _ in range(3):A=box(A,R_);W_=box(W_,R_)
    return up(A/np.maximum(W_,1e-4)*(W_>1e-4))
def qfill(v,w):
    w=w[...,None].astype(np.float32);A,W_=dn(v*w),dn(w);vv=A/np.maximum(W_,1e-5);out=np.zeros_like(vv);acc=np.zeros_like(W_);A,W_=vv*W_,W_
    for r in (1,3,8,23,67):
        a,b=A,W_
        for _ in range(3):a=box(a,r);b=box(b,r)
        g=np.clip(b*8,0,1)*(1-acc);out+=g*a/np.maximum(b,1e-6);acc+=g
    return up(out/np.maximum(acc,1e-4))
def geo(q,X,I,bg,st):
    u,v,w=uv(X,q['P']);ok=(w>.2)&(u>.002)&(u<.998)&(v>.002)&(v<.998);x=np.clip((u*Wd).astype(int),0,Wd-1);y=np.clip((v*H).astype(int),0,H-1);d=np.linalg.norm(q['X'][y,x]-X,axis=-1);ok&=(q['I'][y,x]==I)&(d<.06+.004*w)&~q['e'][y,x]&~bg
    ux,uy,vx,vy=np.gradient(u,axis=1)/st,np.gradient(u,axis=0)/st,np.gradient(v,axis=1)/st,np.gradient(v,axis=0)/st;rho=np.sqrt(np.abs(ux*Wd*vy*H-uy*Wd*vx*H)+1e-8);lr=np.clip(np.log2(np.clip(rho,.02,50)),-5,5);lr=box(lr.astype(np.float32),max(1,6//st))
    bd=np.minimum(np.minimum(u,1-u),np.minimum(v,1-v));wt=(np.exp(-((lr-.1)**2)*np.where(lr<0,2.2,1.6))*q['c'].get('w',1)+1e-4)*(ss(0,.10,bd)+1e-4);return u,v,ok,lr,wt,ux,uy,vx,vy
def frame(a):
    i,out=a;X,I,P=get(i);B=lin(Image.open(f'src/{i:04d}.png'));door=np.isin(I,DOOR);B=clean_door(B,door);sm,sa=smoke(i);num=0;den=0;cv=0;D=0;bg=np.isin(I,BGI)
    cw={}
    for nm,q in K.items():
        g=geo(q,X[4::8,4::8],I[4::8,4::8],bg[4::8,4::8],8);cw[nm]=g[4]*g[2]*(g[3]>-1.5)*(~np.isin(I[4::8,4::8],idx(*q['c']['skip'])) if q['c'].get('skip') else 1)
    tot=sum(cw.values())+1e-12;use=[n for n in cw if np.quantile(cw[n]/tot,.9995)>.01 or (n=='gate' and door.any())]
    for nm in use:
        q=K[nm]
        u,v,ok,lr,wt,ux,uy,vx,vy=geo(q,X,I,bg,1)
        if q['c'].get('skip'):ok&=~np.isin(I,idx(*q['c']['skip']))
        lim=lambda g:np.clip(g,-.003,.003);h,wd=q['S'].shape[:2];O_k=ok&~door;zs=np.zeros((H,Wd,3),np.float32);zm=zs.copy();U,V=u[O_k],v[O_k];g4=[lim(z)[O_k] for z in (ux,uy,vx,vy)];s=0;m=0
        for a_,b_ in ((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)):
            uu=U+g4[0]*a_+g4[1]*b_;vv=V+g4[2]*a_+g4[3]*b_;s=s+bil(q['S'],uu*wd,vv*h)/4
        m=bil(q['M'],U*Wd,V*H);zs[O_k]=s;zm[O_k]=m;s,m=zs,zm
        if 'D' in q:
            c=(box((ok&door).astype(np.float32),12)*(ok&door))[...,None];D=D+c*bil(q['D'],u*q['D'].shape[1],v*q['D'].shape[0])
        ok&=~door&(lr>-1.5);l=np.clip(np.log((B+.004)/(m+.004)),-.8,.8);lm=l.mean(-1,keepdims=True);l=np.where(np.isin(I,GOLD)[...,None],lm*.5,lm*.6+l*.4);s=s*np.exp(qblur(l,ok&(sa[...,0]<.02),q['c'].get('r',9)))
        f0=(box(ok.astype(np.float32),2)*ok)[...,None]
        if i>236 and nm in('far','h96','w132','w160'):f0=np.where(np.isin(I,GOLD+LOW)[...,None]&(np.isin(I,GOLD)|(X[...,2]<30))[...,None],f0*(1-ss(236,248,i)),f0)   # בסוף: הקיר הזהוב רק מן התמונות הקרובות
        cv=np.maximum(cv,f0);ww=f0*wt[...,None];num=num+ww*s;den=den+ww
    S=num/np.maximum(den,1e-9);RR=np.clip(np.log((S+.004)/(B+.004)),-.9,.9);wR=(np.asarray(cv)[...,0]>.05).astype(np.float32)*(~door)*(~bg);gd=np.isin(I,GOLD)
    R=np.where(gd[...,None],qfill(RR,wR*gd),qfill(RR,wR*(~gd))) if gd.any() and (~gd).any() else qfill(RR,wR);R=np.where(door[...,None],D,R)
    FB=B*np.exp(R)
    if i>=240:   # מעבר לשולי התמונה האחרונה: ממשיכים את גוון השכן, כל עצם לעצמו
        z=ss(240,252,i);good=(np.asarray(cv)[...,0]>.6);lB=np.log(B+.004);lS=np.log(S+.004)
        for nm_ in CONT:
            ob=np.isin(I,nm_[0])
            hole=ob&(np.asarray(cv)[...,0]<.999)&((np.abs(X[...,1]-45)>12.5) if nm_[1] else True)   # הפס המוצל שמתחת לקורות נשאר כמו שהוא

            if not hole.any() or (ob&good).sum()<400:continue
            if nm_[1]:lY=lB.mean(-1,keepdims=True);new=np.exp(.6*(lY-qblur(lY,ob,6))+qfill(lS,good&ob))
            else:new=B*np.exp(qfill(np.clip(lS-lB,-.9,.9),good&ob))
            FB=np.where(hole[...,None],FB*(1-z)+new*z,FB)
    a=np.clip(cv*2-1,0,1);O=S*a+(1-a)*FB
    if bg.any():
        cl=(bg&(I==0)&(box(sa[...,0],6)<.004)).astype(np.float32);n_,d_=blur(B,cl,14);Bs=np.where(((cl>0)|(I!=0))[...,None],B,n_/np.maximum(d_,1e-4));f=(~bg).astype(np.float32);x_,y_=O*f[...,None],f[...,None];x_=box(x_,2);y_=box(y_,2);O=np.where(bg[...,None],x_/np.maximum(y_,1e-4),O);q=next(q for q in K.values() if 'F' in q);k=box(f,1)[...,None];k=np.clip((k-.5)*1.5+.5,0,1);O=O*k+(1-k)*background(q,Bs,P)
    tl=np.isin(I,TALE)   # הטלה שבטבעות: לא מציגים דמויות
    if tl.any():
        m_=(box(tl.astype(np.float32),2)>0);n_,d_=blur(O,(~m_&np.isin(I,idx('bayit__','ulam__m_ffffff')+AZ)).astype(np.float32),16);O=np.where(m_[...,None],n_/np.maximum(d_,1e-4),O)
    O=over(O,sm,sa);O=O;Image.fromarray(enc(O)).save(f'{out}/{i:04d}.png');return i,float((np.asarray(cv)>0).mean())
if __name__=='__main__':
    out=sys.argv[2];a=sys.argv[3];fr=list(range(*map(int,a.split(':')))) if ':' in a else [int(x) for x in a.split(',')];os.makedirs(out,exist_ok=True)
    init()
    fr=[i for i in fr if not os.path.exists(f'{out}/{i:04d}.png')]
    with Pool(int(os.environ.get('N','4'))) as p:
        for r in p.imap(frame,[(i,out) for i in fr]):print(*r,flush=True)
