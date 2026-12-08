"""Genera un caso de prueba y analiza sus píxeles con OpenCV. Requiere numpy, Pillow y opencv-python."""
from pathlib import Path
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS = 20
W, H = 900, 1080
ZONE = (365, 625)
LANES = (94, 185, 276)
# Entrada de prueba: posición horizontal según el segundo, por carril.
ROUTES = [
    [(0, -100), (1, 60), (4, 464), (10, 464), (14, 960), (18, 1060)],
    [(0, -130), (3, -90), (10, 685), (13, 970), (18, 1040)],
    [(0, -150), (6, -85), (10, 420), (12, 420), (17, 970), (18, 1040)],
]
BG, PAPER, MUTE = '#0e1c25', '#f1f3e9', '#a7bbc1'
MINT, AMBER = '#74ebc2', '#ffcc7f'
FONT_DIR = Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts'

def font(size, bold=False):
    for face in [FONT_DIR / ('segoeuib.ttf' if bold else 'segoeui.ttf'),
                 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf']:
        try:
            return ImageFont.truetype(str(face), size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)

F = {s: font(s, b) for s, b in [(20,False),(23,False),(25,False),(30,True),(38,True),(54,True)]}

def empty_scene():
    im = Image.new('RGB', (820, 350), '#263b43')
    d = ImageDraw.Draw(im)
    for y in [50, 140, 230, 320]:
        for x in range(0, 820, 42):
            d.line((x, y, x+22, y), fill='#547078', width=2)
    return np.array(im)

def camera_frame(background, t):
    im = Image.fromarray(background)
    d = ImageDraw.Draw(im)
    for route,y,color in zip(ROUTES,LANES,['#c3d7dc','#c3bdad','#a6c9bb']):
        times, positions = zip(*route)
        x = round(np.interp(t, times, positions))
        d.rounded_rectangle((x-43,y-16,x+42,y+16),radius=4,fill=color)
        for rib in range(-35,19,8):
            d.line((x+rib,y-12,x+rib,y+12),fill='#829496',width=2)
        d.rectangle((x+22,y-15,x+26,y+15),fill='#617d82')
        d.rectangle((x+31,y-10,x+38,y+10),fill='#627e88')
    return np.asarray(im)

def observe(frame, reference):
    diff = cv2.cvtColor(cv2.absdiff(frame, reference), cv2.COLOR_RGB2GRAY)
    mask = cv2.threshold(diff, 35, 255, cv2.THRESH_BINARY)[1]
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((7,7),np.uint8))
    contours = cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
    return [cv2.boundingRect(c) for c in contours if cv2.contourArea(c)>260]

def duration(frames):
    return f'{frames/FPS:.1f}'.replace('.', ',')+' s'

def render(output):
    out = Path(output)
    out.parent.mkdir(exist_ok=True,parents=True)
    video = cv2.VideoWriter(str(out),cv2.VideoWriter_fourcc(*'mp4v'),FPS,(W,H))
    if not video.isOpened():
        raise RuntimeError('No se pudo abrir el codificador MP4')
    base = empty_scene()
    counted = [0,0,0]
    expected = [0,0,0]
    for n in range(18*FPS+3*FPS):
        t=min(n/FPS,18-1/FPS)
        frame=camera_frame(base,t)
        boxes=observe(frame,base)
        scene=Image.fromarray(frame)
        sd=ImageDraw.Draw(scene,'RGBA')
        sd.rectangle((ZONE[0],44,ZONE[1],323), fill=(120,240,198,22),outline=(116,235,194,220),width=2)
        sd.text((ZONE[0]+8,8),'Zona de carga',font=F[23],fill=MINT)
        for x,y,w,h in boxes:
            cx=x+(w-1)/2
            lane=min(range(3),key=lambda i:abs(LANES[i]-(y+h/2)))
            inside=ZONE[0]<=cx<=ZONE[1]
            if n<18*FPS and inside:
                counted[lane]+=1
            col=AMBER if inside else MINT
            sd.rectangle((x-3,y-3,x+w+2,y+h+2),outline=col,width=2)
            sd.ellipse((cx-3,y+h/2-3,cx+3,y+h/2+3),fill=col)
        if n<18*FPS:
            for i,route in enumerate(ROUTES):
                ts,xs=zip(*route)
                expected[i]+=ZONE[0]<=round(np.interp(t,ts,xs))-0.5<=ZONE[1]
        im=Image.new('RGB',(W,H),BG)
        d=ImageDraw.Draw(im)
        def label(x,y,s,size,col=PAPER): d.text((x,y),s,font=F[size],fill=col)
        label(40,32,'VISIÓN POR COMPUTADORA   /   LOGÍSTICA',20,MINT)
        label(40,86,'¿Qué camión pasa más',54)
        label(40,151,'tiempo en la zona de carga?',54)
        label(40,236,'Escena simulada  ·  Cámara fija  ·  Análisis de píxeles',25,MUTE)
        im.paste(scene,(40,305))
        label(40,687,'Tiempo dentro de la zona',30)
        for i,amount in enumerate(counted):
            y=751+i*56
            label(40,y,f'Carril {i+1}',25)
            d.rounded_rectangle((166,y+11,680,y+23),6,fill='#273d46')
            width=min(514,int(amount/FPS*52))
            if width>1: d.rounded_rectangle((166,y+11,166+width,y+23),6,fill=AMBER if i==0 else MINT)
            label(716,y-5,duration(amount),30)
        d.line((40,941,860,941),fill='#48616a')
        label(40,959,'El reloj cuenta mientras el centro del vehículo está en la zona.',25)
        label(40,1014,'Fernando Lizarraga   ·   github.com/alejandro7489',23,MUTE)
        video.write(cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR))
        if n==FPS*9: im.save(out.with_suffix('.png'))
    video.release()
    assert all(abs(a-b)<=1 for a,b in zip(counted,expected)), (counted,expected)
    probe=cv2.VideoCapture(str(out))
    assert int(probe.get(cv2.CAP_PROP_FRAME_COUNT))==21*FPS
    probe.release()
    print('Fotogramas medidos:',counted,'Referencia:',expected)

if __name__=='__main__':
    import sys
    render(sys.argv[1])
