from PIL import Image, ImageDraw, ImageFilter
import random, math
random.seed(4)
def grad(w,h,a,b):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h; d.line([(0,y),(w,y)],fill=tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3)))
    return im
def mono(name,bg,line,bus,nx=6,ny=20,half=True,frame=(205,210,214),gap=(230,235,240)):
    W,H=720,1240; im=Image.new('RGB',(W,H),frame); d=ImageDraw.Draw(im); m=16
    d.rectangle([m,m,W-m,H-m],fill=gap); cw=(W-2*m-10)/nx; ch=(H-2*m-(26 if half else 10))/ny
    for i in range(nx):
        for j in range(ny):
            x=m+5+i*cw; y=m+5+j*ch+(16 if half and j>=ny/2 else 0); k=random.randint(-4,4)
            d.rectangle([x+1.5,y+1.5,x+cw-1.5,y+ch-1.5],fill=tuple(max(0,c+k) for c in bg))
            for b in range(1,6): d.line([(x+cw*b/6,y+2),(x+cw*b/6,y+ch-2)],fill=bus,width=1)
            for c in ((x+1,y+1),(x+cw-1,y+1),(x+1,y+ch-1),(x+cw-1,y+ch-1)): d.regular_polygon((c[0],c[1],6),4,fill=gap,rotation=45)
    im.save(name)
mono('mono.png',(14,24,58),0,(70,86,125))
mono('black.png',(15,17,22),0,(40,43,51),frame=(14,14,16),gap=(26,28,34))
mono('bif.png',(10,58,66),0,(90,150,155),nx=6,ny=12,half=False,frame=(190,200,205),gap=(150,190,195))
# полікристал
W,H=720,1240; im=Image.new('RGB',(W,H),(214,218,222)); d=ImageDraw.Draw(im); m=18; d.rectangle([m,m,W-m,H-m],fill=(150,170,200)); cw=(W-2*m-8)/6; ch=(H-2*m-8)/10
for i in range(6):
    for j in range(10):
        x0,y0=int(m+4+i*cw+3),int(m+4+j*ch+3); w,h=int(cw-6),int(ch-6)
        c=Image.new('RGB',(w,h),(24,62,150)); cd=ImageDraw.Draw(c)
        for _ in range(26):
            x,y=random.random()*w,random.random()*h; k=random.random(); r=18+random.random()*34
            cd.polygon([(x+r*math.cos(a+random.random())*random.uniform(.5,1),y+r*math.sin(a)*random.uniform(.5,1)) for a in (0,1.2,2.4,3.6,4.9)],fill=(int(16+34*k),int(50+62*k),int(125+95*k)))
        for b in (1,2,3): cd.line([(w*b/4,0),(w*b/4,h)],fill=(120,145,190),width=3)
        im.paste(c,(x0,y0))
im.save('poly.png')
# старі круглі елементи
W,H=1000,640; im=Image.new('RGB',(W,H),(190,196,200)); d=ImageDraw.Draw(im); d.rectangle([20,20,W-20,H-20],fill=(222,224,220))
for i in range(6):
    for j in range(4):
        x=32+i*156+78; y=26+j*148+74; d.ellipse([x-71,y-71,x+71,y+71],fill=(18+random.randint(0,6),26,62)); 
        for b in (-24,24): d.line([(x+b,y-66),(x+b,y+66)],fill=(180,190,205),width=4)
im.save('round.png')

mono('msbt.png',(20,34,84),0,(80,98,140),nx=6,ny=12,half=False,frame=(205,210,214),gap=(176,184,192))
Image.open('msbt.png').transpose(Image.ROTATE_90).save('msbp.png')
