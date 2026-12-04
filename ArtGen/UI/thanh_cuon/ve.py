# Vẽ hai sprite thanh cuộn (UI/Kit/ScrollCue, người dùng 2026-12-05): viên thuốc (đĩa tròn 20 px, 9 mảnh) và mũi tên chữ V; trắng, viền nâu
# Ink2 mảnh để còn thấy trên nền giấy. Chạy: py -3 -I ve.py "<project>/Assets/03 Art/Kit" rồi menu PokiClash/Prefab/Thanh cuộn cho mọi danh sách.
import math, sys
from PIL import Image
INK=(90,70,54); RIM_A=0.85; SS=8
def render(w,h,dist,core,rim):
    im=Image.new("RGBA",(w,h))
    px=im.load()
    for y in range(h):
        for x in range(w):
            cw=cr=0
            for sy in range(SS):
                for sx in range(SS):
                    d=dist(x+(sx+.5)/SS, y+(sy+.5)/SS)
                    if d<=core: cw+=1
                    elif d<=core+rim: cr+=1
            n=SS*SS; aw=cw/n; ar=cr/n*RIM_A
            a=aw+ar
            if a<=0: px[x,y]=(255,255,255,0); continue
            # trộn màu theo phần đóng góp
            r=(255*aw+INK[0]*ar)/a; g=(255*aw+INK[1]*ar)/a; b=(255*aw+INK[2]*ar)/a
            px[x,y]=(round(r),round(g),round(b),round(min(1,a)*255))
    return im
# viên thuốc: 20x20, bán kính ngoài 10
D=20; R=10; RIM=2.5
thanh=render(D,D,lambda x,y: math.hypot(x-D/2,y-D/2),R-RIM,RIM)
thanh.save(sys.argv[1]+"/ui_cuon_thanh.png")
# mũi tên chữ V: 56x34, nét 7 px, viền 2,5
W,H=56,34
P=[(9,9),(28,25),(47,9)]
def seg(px_,py_,a,b):
    ax,ay=a; bx,by=b; dx,dy=bx-ax,by-ay
    t=max(0,min(1,((px_-ax)*dx+(py_-ay)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px_-(ax+t*dx),py_-(ay+t*dy))
mui=render(W,H,lambda x,y: min(seg(x,y,P[0],P[1]),seg(x,y,P[1],P[2])),3.5,2.5)
mui.save(sys.argv[1]+"/ui_cuon_mui.png")
