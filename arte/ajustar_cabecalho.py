"""Troca a foto e o selo de verificado de um card de tweet que já está pronto (1080x1350),
sem mexer em mais nada. Uso: python3 arte/ajustar_cabecalho.py pasta_saida card1.png card2.png ..."""
import sys, math, numpy as np
from PIL import Image, ImageDraw
def badge(im,bx,by,R_out=16,R_in=13.3):
    S=8;W=44
    c=Image.new('RGB',(W*S,W*S),'white'); g=ImageDraw.Draw(c); ox=oy=W*S/2
    pts=[(ox+math.cos(i*math.pi/8)*(R_in if i%2 else R_out)*S, oy+math.sin(i*math.pi/8)*(R_in if i%2 else R_out)*S) for i in range(16)]
    g.polygon(pts,fill=(29,155,240)); k=R_out/22
    ck=[(ox+x*k*S,oy+y*k*S) for x,y in [(-9,1),(-2,8),(10,-7)]]
    g.line(ck,fill='white',width=int(4.5*k*S),joint='curve')
    for p in (ck[0],ck[2]): r=4.5*k*S/2; g.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill='white')
    im.paste(c.resize((W,W),Image.LANCZOS),(int(round(bx-W/2)),int(round(by-W/2))))
def processa(src,dst,avatar):
    im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(int)
    nonw=a.sum(2)<720
    col=nonw[:,100:235]; ys=np.where(col.any(1))[0]
    # avatar: first contiguous run of rows
    top=ys[0]; bot=top
    while bot+1<len(nonw) and col[bot+1].any(): bot+=1
    sub=nonw[top:bot+1,90:240]; xs=np.where(sub.any(0))[0]
    x0,x1=xs[0]+90,xs[-1]+90; cx=(x0+x1)/2; cy=(top+bot)/2; D=max(x1-x0,bot-top)+1
    blue=(a[:,:,2]-a[:,:,0]>60)&(a[:,:,2]>200)
    by_,bx_=np.where(blue[top-10:top+80,480:620]); bys=by_+top-10; bxs=bx_+480
    ocx=(bxs.min()+bxs.max())/2; ocy=(bys.min()+bys.max())/2
    S=8; av=Image.open(avatar).convert('RGB').resize((D*S,D*S),Image.LANCZOS)
    m=Image.new('L',(D*S,D*S),0); ImageDraw.Draw(m).ellipse([0,0,D*S-1,D*S-1],fill=255)
    big=Image.new('RGB',((D+8)*S,(D+8)*S),'white'); big.paste(av,(4*S,4*S),m)
    im.paste(big.resize((D+8,D+8),Image.LANCZOS),(int(round(cx-D/2-4)),int(round(cy-D/2-4))))
    ImageDraw.Draw(im).rectangle([bxs.min()-5,bys.min()-6,bxs.max()+10,bys.max()+6],fill='white')
    badge(im,ocx+3.5,ocy-1)
    im.save(dst)
    print(src,'avatar',top,bot,x0,x1,'badge',ocx,ocy)
if __name__=='__main__':
    for s in sys.argv[2:]:
        import os; processa(s, os.path.join(sys.argv[1],os.path.basename(s)), str(__import__('pathlib').Path(__file__).resolve().parent.parent/'assets'/'avatar.jpg'))
