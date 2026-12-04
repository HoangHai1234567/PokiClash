# mô phỏng shader UIHomeRim (blend Linear) trên nền tuyết / cỏ, nhiều độ dày
import sys, numpy as np
from PIL import Image, ImageDraw
A = sys.argv[1]  # thư mục Assets/03 Art
def lin(c): c=c/255.0; return np.where(c<=0.04045,c/12.92,((c+0.055)/1.055)**2.4)
def srgb(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*c**(1/2.4)-0.055)*255
def disk_max(a, r):
    # max alpha trong vòng tròn bán kính r (12 hướng như shader + tâm)
    out=np.zeros_like(a); H,W=a.shape
    n=12 if r<5 else 8
    for k in range(n):
        ang=k*2*np.pi/n + (0 if n==12 else np.pi/8)
        dx,dy=int(round(np.cos(ang)*r)),int(round(np.sin(ang)*r))
        sh=np.zeros_like(a)
        ys=slice(max(0,dy),H+min(0,dy)); yd=slice(max(0,-dy),H+min(0,-dy))
        xs=slice(max(0,dx),W+min(0,dx)); xd=slice(max(0,-dx),W+min(0,-dx))
        sh[yd,xd]=a[ys,xs]; out=np.maximum(out,sh)
    return out
def comp(bg, sprites, width, soft, rimcol=(0.13,0.09,0.06), rima=1.0, softa=0.4):
    canvas=lin(np.asarray(bg,dtype=np.float64)[...,:3])
    for im,(x,y),k in sprites:
        im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
        a=np.asarray(im,dtype=np.float64)[...,3]/255; rgb=lin(np.asarray(im,dtype=np.float64)[...,:3])
        pad=16; A2=np.pad(a,pad); R=np.pad(rgb,((pad,pad),(pad,pad),(0,0)))
        rim=disk_max(A2,width) if width>0 else 0*A2; sf=disk_max(A2,soft) if soft>0 else 0*A2
        out=np.maximum(rim*rima, sf*softa)*(1-A2)
        col=np.array(rimcol)  # màu shader là hằng Linear? Color property được chuyển sang Linear: dùng lin
        col=lin(np.array(rimcol)*255)
        H,W=A2.shape; y0,x0=y-pad,x-pad
        reg=canvas[y0:y0+H,x0:x0+W]
        reg[:]=reg*(1-out[...,None])+col*out[...,None]
        reg[:]=reg*(1-A2[...,None])+R*A2[...,None]
    return Image.fromarray(srgb(canvas).astype(np.uint8))
snow=Image.open(f'{A}/Seasons/Resources/Seasons/noel/map/home_base.png').convert('RGB')
grass=Image.open(f'{A}/Home/home_base.png').convert('RGB')
def crop(b): # vùng giữa đảo, phóng 3.16/ (màn) ~ 1.4
    c=b.crop((900,500,1300,760)); return c.resize((int(c.width*1.6),int(c.height*1.6)),Image.LANCZOS)
sn=lambda n: Image.open(f'{A}/Seasons/Resources/Seasons/noel/map/{n}.png').convert('RGBA')
gr=lambda n: Image.open(f'{A}/Home/{n}.png').convert('RGBA')
rows=[]
for label,bgimg,ld in (('tuyet',snow,sn),('co',grass,gr)):
    bg=crop(bgimg)
    for w,s in ((0,0),(2.6,6),(4,10),(5,12)):
        sp=[(ld('home_b_main_t2'),(24,60),0.4),(ld('home_b_kitchen'),(230,130),0.4),(ld('home_b_forge_t2'),(420,40),0.4)]
        im=comp(bg,sp,w,s)
        d=ImageDraw.Draw(im); d.rectangle((0,0,170,22),fill=(0,0,0)); d.text((4,4),f'{label} w={w} soft={s}',fill=(255,255,255))
        rows.append(im)
W=rows[0].width; H=rows[0].height
sheet=Image.new('RGB',(W*4,H*2))
for i,im in enumerate(rows): sheet.paste(im,((i%4)*W,(i//4)*H))
sheet.save(sys.argv[2]); print(sheet.size)
