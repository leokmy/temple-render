import numpy as np,json,sys,os
from PIL import Image
from multiprocessing import Pool
H,Wd=1080,1920;NM=json.load(open('pos/names.json'));KEYS=[204,235]
lin=lambda a:(np.asarray(a)[...,:3].astype(np.float32)/255)**2.2
enc=lambda a:(np.clip(a,0,1)**(1/2.2)*255+.5).astype(np.uint8)
idx=lambda *p:[k+1 for k,n in enumerate(NM) if n.startswith(p)]
DOOR=idx('nikanor_door')
def bil(im,u,v):
    h,w=im.shape[:2];u=np.clip(u-.5,0,w-1.001);v=np.clip(v-.5,0,h-1.001);x=u.astype(int);y=v.astype(int);a=(u-x)[...,None];b=(v-y)[...,None]
    return (im[y,x]*(1-a)+im[y,x+1]*a)*(1-b)+(im[y+1,x]*(1-a)+im[y+1,x+1]*a)*b
def box(a,r):
    for ax in (0,1):
        p=[(0,0)]*a.ndim;p[ax]=(r+1,r);c=np.cumsum(np.pad(a,p,mode='edge'),ax,dtype=np.float64)
        n=a.shape[ax];a=((np.take(c,np.arange(2*r+1,n+2*r+1),ax)-np.take(c,np.arange(0,n),ax))/(2*r+1)).astype(np.float32)
    return a
def blur(v,w,r):   # ממוצע מקומי משוקלל
    w=w[...,None];a,b=v*w,w.astype(np.float32)
    for _ in range(3):a=box(a,r);b=box(b,r)
    return a,b[...,0:1]
def fill(v,w):     # השלמת אזורים שלא נראו בתמונה: ממוצע של סביבה הולכת וגדלה
    out=np.zeros_like(v);acc=np.zeros(v.shape[:2]+(1,),np.float32)
    for r in (3,10,30,90,270):
        a,b=blur(v,w,r);g=np.clip(b*8,0,1)*(1-acc);out+=g*a/np.maximum(b,1e-6);acc+=g
    return out/np.maximum(acc,1e-4)
def edges(X,I):    # קרבה לגבול בין משטחים
    e=np.zeros(I.shape,bool);C=np.load if 0 else None
    for ax in (0,1):
        d=np.abs(np.diff(I.astype(int),axis=ax))>0
        s=[slice(None)]*2;s[ax]=slice(0,-1);t=[slice(None)]*2;t[ax]=slice(1,None)
        e[tuple(s)]|=d;e[tuple(t)]|=d
        if ax==0:dd=np.linalg.norm(X[2:]-2*X[1:-1]+X[:-2],axis=-1);e[1:-1]|=dd>.12
        else:dd=np.linalg.norm(X[:,2:]-2*X[:,1:-1]+X[:,:-2],axis=-1);e[:,1:-1]|=dd>.12
    return e
def load(i):return np.load(f'pos/p{i:04d}.npy'),np.load(f'pos/p{i:04d}i.npy'),np.load(f'pos/p{i:04d}n.npy').astype(np.float32)/127
K={}
GOLD=idx('ulam__m_e0a82a')
def prep(q,I):   # זהב: המרקם מן התמונה, הגוון מן המודל. דלתות: רק מרקם עדין בבהירות
    L=np.log(q['S']+.004);h,w=L.shape[:2];y=(np.arange(h)*H//h);x=(np.arange(w)*Wd//w);I2=I[y][:,x];M=np.log(q['M'][y][:,x]+.004)
    g=np.isin(I2,GOLD).astype(np.float32);d=M-L;a,b=blur(d,g,28);low=a/np.maximum(b,1e-3)
    lum=low.mean(-1,keepdims=True);low=(low-lum)+.6*lum;q['S']=np.where(g[...,None]>0,np.exp(L+low)-.004,q['S']).astype(np.float32)
    g=np.isin(I2,DOOR).astype(np.float32);Y=L.mean(-1,keepdims=True);a,b=blur(Y,g,16);q['D']=np.where(g[...,None]>0,np.clip(Y-a/np.maximum(b,1e-3),-.35,.35),0).astype(np.float32)
def init():
    for k in KEYS:
        X,I,N=load(k);e=box(edges(X,I).astype(np.float32),2)>0;K[k]=dict(X=X,I=I,e=e,P=np.load(f'pos/c{k:04d}.npy'),S=lin(Image.open(f'k{k}.png').convert('RGB')),M=lin(Image.open(f'src/{k:04d}.png')));prep(K[k],I)
def uv(X,P):
    c=X@P[:,:3].T.astype(np.float32)+P[:,3].astype(np.float32);w=np.maximum(c[...,3],1e-3);return (c[...,0]/w*.5+.5),(.5-c[...,1]/w*.5),c[...,3]
def key(k,X,I):
    q=K[k];u,v,w=uv(X,q['P']);ok=(w>.2)&(u>.002)&(u<.998)&(v>.002)&(v<.998)
    x=np.clip((u*Wd).astype(int),0,Wd-1);y=np.clip((v*H).astype(int),0,H-1);d=np.linalg.norm(q['X'][y,x]-X,axis=-1)
    ok&=(q['I'][y,x]==I)&(d<.06+.004*w)&~q['e'][y,x]
    h,wd=q['S'].shape[:2];du=np.gradient(u,axis=1),np.gradient(v,axis=1);dv=np.gradient(u,axis=0),np.gradient(v,axis=0);lim=lambda g:np.clip(g,-.002,.002)
    s=0;m=0
    for a,b in ((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)):
        uu=u+lim(du[0])*a+lim(dv[0])*b;vv=v+lim(du[1])*a+lim(dv[1])*b
        s=s+bil(q['S'],uu*wd,vv*h)/4;m=m+bil(q['M'],uu*Wd,vv*H)/4
    return ok,s,m
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def frame(a):
    i,mode=a;X,I,N=load(i);B=lin(Image.open(f'src/{i:04d}.png'));t=ss(210,233,i);door=np.isin(I,DOOR);num=0;den=0;cv=0;dn=0;dw=0
    for k,tw in zip(KEYS,(1-t,t)):
        ok,s,m=key(k,X,I)
        if mode=='or':
            u,v,_=uv(X,K[k]['P']);q=K[k]['D'];c=(box((ok&door).astype(np.float32),12)*(ok&door))[...,None]*(k==235);dn=dn+c*bil(q,u*q.shape[1],v*q.shape[0]);dw=dw+c
        if mode=='or':   # האור מן המודל: היחס בין הפריים למודל בתמונה, מוחלק
            ok&=~door;l=np.clip(np.log((B+.004)/(m+.004)),-.6,.6);n,d=blur(l,ok.astype(np.float32),9);s=s*np.exp(n/np.maximum(d,1e-3)*(d>1e-3))
        f0=(box(ok.astype(np.float32),2)*ok)[...,None];cv=np.maximum(cv,f0);w=f0*(tw+.002);num=num+w*s;den=den+w
    S=num/np.maximum(den,1e-6);cov=(den>1e-3)[...,0];raw=cov.astype(np.float32)
    r=np.clip(np.log((S+.004)/(B+.004)),-.9,.9);n_door=(~door).astype(np.float32) if mode=='or' else 1
    R=fill(r,raw*n_door)
    if mode=='or':R=np.where(door[...,None],dn,R)
    a=np.clip(cv*2-1,0,1);O=S*a+(1-a)*B*np.exp(R)
    Image.fromarray(enc(O)).save(f'out_{mode}/{i:04d}.png');return i,float(cov.mean())
if __name__=='__main__':
    mode=sys.argv[1];fr=[int(x) for x in sys.argv[2].split(',')];os.makedirs('out_'+mode,exist_ok=True)
    with Pool(4,init) as p:
        for r in p.imap(frame,[(i,mode) for i in fr]):print(*r,flush=True)
