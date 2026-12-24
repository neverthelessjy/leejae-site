# 표지 '비급': 노란 능화문 표지, 붉은 실 다섯 땀, 제목 쪽지. python cover_book.py [가로 화소]
import sys,os,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
H=os.path.dirname(os.path.abspath(__file__));t0=time.time();W=int(sys.argv[1]) if len(sys.argv)>1 else 1240
s=W/210;HH=int(297*s);rng=np.random.default_rng(4);mm=lambda v:int(round(v*s))
def noise(cells,seed,sx=1,sy=1):
    r=np.random.default_rng(seed).random((max(2,int(cells*1.414*sy)),max(2,int(cells*sx)))).astype('f4')
    return np.asarray(Image.fromarray(r).resize((W,HH),Image.BICUBIC))
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),'f4')/255
def gb(im,r): return np.asarray(im.filter(ImageFilter.GaussianBlur(r)),'f4')/255
# 능화문: 마름모 격자 안의 꽃
im=Image.new('L',(W,HH),0);d=ImageDraw.Draw(im);tw,th=21*s,29.7*s;lw=max(1,mm(.55))
for j in range(-1,22):
    for i in range(-1,12):
        cx=i*tw+(j%2)*tw/2;cy=j*th/2
        for k in (1,.86): d.polygon([(cx,cy-th/2*k),(cx+tw/2*k,cy),(cx,cy+th/2*k),(cx-tw/2*k,cy)],outline=255,width=lw)
        for q in range(8):
            a=q*np.pi/4;R=(5.0 if q%2==0 else 3.7)*s;pts=[]
            for u in np.linspace(0,1,14): pts.append((R*(.25+.75*u),np.sin(u*np.pi)**.8*(1.25 if q%2==0 else .9)*s))
            pol=[(x,y) for x,y in pts]+[(x,-y) for x,y in pts[::-1]];d.polygon([(cx+x*np.cos(a)-y*np.sin(a),cy+(x*np.sin(a)+y*np.cos(a))) for x,y in pol],outline=255,width=lw)
        d.ellipse([cx-1.1*s,cy-1.1*s,cx+1.1*s,cy+1.1*s],fill=255)
h=gb(im,.16*s);gy,gx=np.gradient(h);em=np.clip(-(gx+gy)*s*.20,-.22,.22)
fib=noise(420,1,.25,1)*.5+noise(500,2,1,.2)*.5;fine=rng.normal(size=(HH,W)).astype('f4');cl=noise(5,3)*.6+noise(14,4)*.4
Y,X=np.mgrid[0:HH,0:W].astype('f4')/s;ed=np.minimum(np.minimum(X,210-X),np.minimum(Y,297-Y))
wear=np.exp(-ed/7)*(.5+noise(40,5))
L=1+em*(.75+.5*noise(9,6))+(fib-.5)*.13+fine*.018+(cl-.5)*.20-wear*.24+h*.05
img=np.array([222,166,58],'f4')*L[...,None];img[...,2]-=(cl-.5)*30
def paste(mask,color,op=1.): 
    global img;m=(np.clip(mask,0,1)*op)[...,None];img=img*(1-m)+color*m
def shadow(mask,dx,dy,r,op):
    global img;m=blur(np.roll(np.roll(mask,mm(dy),0),mm(dx),1),r*s);img=img*(1-op*m)[...,None]
# 책등 쪽 접힌 골
img*=(1-.16*np.exp(-((X-17.5)/1.1)**2)+.07*np.exp(-((X-19.6)/.9)**2))[...,None]
# 붉은 실
th=Image.new('L',(W,HH),0);d=ImageDraw.Draw(th);w=1.7;hole=[22,85,148.5,212,275]
def seg(x0,y0,x1,y1): d.rounded_rectangle([x0*s,y0*s,x1*s,y1*s],radius=w*s/2,fill=255)
seg(13-w/2,-3,13+w/2,300)
for y in hole: seg(-3,y-w/2,13+w/2,y+w/2)
m=gb(th,.10*s);shadow(m,.7,.9,.7,.55);edge=gb(th,.45*s);tw=.5+.5*np.sin((X*1.0+Y*1.0)*2*np.pi/1.15)
paste(m,(np.array([176,30,28],'f4')*((.52+.62*edge**1.5)*(.78+.34*tw))[...,None]))
# 제목 쪽지
x0,y0,x1,y1=112,19,184,232;sl=Image.new('L',(W,HH),0);ImageDraw.Draw(sl).rectangle([x0*s,y0*s,x1*s,y1*s],fill=255)
rough=(noise(260,7)-.5)*.9;m=np.clip((gb(sl,.35*s)-.5+rough*.22)*7+.5,0,1);shadow(m,.5,.7,.9,.38)
P=1+(noise(500,8,.2,1)-.5)*.09+(noise(420,9,1,.2)-.5)*.07+(noise(8,10)-.5)*.09+fine*.012+em*.05
se=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y));P-=np.exp(-np.maximum(se,0)/3)*.07
paste(m,np.array([244,233,208],'f4')*P[...,None])
ink=Image.new('L',(W,HH),0);d=ImageDraw.Draw(ink)
for o,w_ in ((3.2,.9),(4.9,.25)): d.rectangle([(x0+o)*s,(y0+o)*s,(x1-o)*s,(y1-o)*s],outline=255,width=max(1,mm(w_)))
def ch(c,cx,cy,size,font):
    f=ImageFont.truetype(font,int(size*s));b=f.getbbox(c);d.text((cx*s-(b[0]+b[2])/2,cy*s-(b[1]+b[3])/2),c,font=f,fill=255)
G='C:/Windows/Fonts/H2GSRB.TTF'
for c,y in zip('정공법',(56,113,170)): ch(c,(x0+x1)/2,y,55,G)
for c,y in zip('통합본',(203.5,212.5,221.5)): ch(c,(x0+x1)/2,y,8.6,G)
m=gb(ink,.07*s);bleed=gb(ink,.4*s);dry=np.clip(.90+(noise(300,11)-.5)*.12,0,1)
img*=(1-.12*bleed)[...,None];paste(m*dry,np.array([26,22,20],'f4'))
lg=Image.open(H+'/../../promo/assets/leejae-logo-bubble-black.png').convert('RGBA');q=mm(17);lg=lg.resize((q,int(q*lg.height/lg.width)),Image.LANCZOS)
la=Image.new('L',(W,HH),0);la.paste(lg.split()[3],(mm(139.5),mm(249)));lc=Image.new('RGB',(W,HH));lc.paste(lg.convert('RGB'),(mm(139.5),mm(249)))
lum=np.asarray(lc.convert('L'),'f4')/255;a=np.asarray(la,'f4')/255;paste(a*(1-lum)*.92,np.array([26,22,20],'f4'))
Image.fromarray(np.clip(img,0,255).astype('uint8')).save(H+'/cover-book.png');print('book',W,round(time.time()-t0,1),'s')
