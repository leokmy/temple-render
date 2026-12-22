import struct,numpy as np
def read(p):
    b=open(p,'rb').read();o=8;ch=[];nm=None
    def z(o):
        e=b.index(b'\0',o);return b[o:e].decode(),e+1
    while b[o]:
        n,o=z(o);t,o=z(o);s=struct.unpack_from('<i',b,o)[0];o+=4;d=b[o:o+s]
        if n=='channels':
            q=0
            while d[q]:
                e=d.index(b'\0',q);ch.append((d[q:e].decode(),struct.unpack_from('<i',d,e+1)[0]));q=e+17
        if n=='dataWindow':x0,y0,x1,y1=struct.unpack('<4i',d)
        if n=='compression':assert d[0]==0,d[0]
        o+=s
    o+=1;w,h=x1-x0+1,y1-y0+1;o+=8*h
    ls=sum(w*(2 if t==1 else 4) for _,t in ch);a=np.frombuffer(b,np.uint8,offset=o,count=(ls+8)*h).reshape(h,ls+8)[:,8:]
    r={};q=0
    for n,t in ch:
        k=w*(2 if t==1 else 4);r[n]=np.frombuffer(a[:,q:q+k].tobytes(),{0:np.uint32,1:np.float16,2:np.float32}[t]).reshape(h,w);q+=k
    return r
