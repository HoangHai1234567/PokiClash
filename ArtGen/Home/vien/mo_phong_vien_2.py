import sys, numpy as np
from PIL import Image, ImageDraw
exec(open('sim.py',encoding='utf-8').read().split("snow=Image.open")[0])  # lin, srgb, disk_max, comp
A=sys.argv[1]
snow=Image.open(f'{A}/Seasons/Resources/Seasons/noel/map/home_base.png').convert('RGB')
grass=Image.open(f'{A}/Home/home_base.png').convert('RGB')
sn=lambda n: Image.open(f'{A}/Seasons/Resources/Seasons/noel/map/{n}.png').convert('RGBA')
gr=lambda n: Image.open(f'{A}/Home/{n}.png').convert('RGBA')
# màu mực của chính ảnh: trung vị các điểm tối nhất
im=np.asarray(gr('home_b_main_t2'),dtype=np.float64); a=im[...,3]>250; L=im[...,:3].sum(-1)
dark=im[a & (L<np.percentile(L[a],6))][:,:3]; ink=np.median(dark,0); print('ink rgb', ink)
V=[('goc',0,0,(0,0,0),0,0),
   ('dang dung 4/9',4,9,(33,23,15),1.0,0.35),
   ('A 2px mau muc',2,0,tuple(ink),0.9,0),
   ('B 1.6px nhat',1.6,0,(92,64,41),0.75,0),
   ('C 2.4px + vanh nhe',2.4,5,(92,64,41),0.6,0.10),
   ('D 1.3px',1.3,0,tuple(ink),0.6,0)]
def crop(b): c=b.crop((930,520,1270,740)); return c.resize((int(c.width*1.2),int(c.height*1.2)),Image.LANCZOS)
rows=[]
for label,bgimg,ld in (('tuyet',snow,sn),('co',grass,gr)):
    bg=crop(bgimg)
    for name,w,s,col,ra,sa in V:
        sp=[(ld('home_b_main_t2'),(20,40),0.3),(ld('home_b_well'),(170,30),0.3),(ld('home_b_storage'),(160,120),0.3),(ld('home_b_kitchen'),(262,70),0.3)]
        im=comp(bg,sp,w,s,rimcol=tuple(np.array(col)/255),rima=ra,softa=sa)
        d=ImageDraw.Draw(im); d.rectangle((0,0,150,16),fill=(0,0,0)); d.text((3,2),name,fill=(255,255,255))
        rows.append(im)
W,H=rows[0].size; n=len(V)
sheet=Image.new('RGB',(W*3,H*4))
# tuyết: 6 ô (2 hàng x 3), cỏ: 6 ô
for i,im in enumerate(rows): sheet.paste(im,((i%3)*W,(i//3)*H))
sheet.save(sys.argv[2]); print(sheet.size)
