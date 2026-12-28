from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import struct

root = Path(__file__).resolve().parent
face = root/'fonts/LXGWWenKaiScreen.ttf'
atlas = root/'clear_zh/resources/font/upheavalextended.fnt'
data = atlas.read_bytes()
blocks = {}
i = 4
while i+5 <= len(data):
    tag, n = struct.unpack_from('<BI', data, i)
    blocks[tag] = data[i+5:i+5+n]
    i += n+5
pages = [Image.open(atlas.parent/name.decode()).getchannel('A')
         for name in blocks[3].rstrip(b'\0').split(b'\0')]
glyphs = {r[0]:r[1:] for r in struct.iter_unpack('<I4H3hBB',blocks[4])}
out = Image.new('RGB',(1140,710),'#17191e')
draw = ImageDraw.Draw(out)
def label(x,y,text,size=18,color='#aab5c5'):
    draw.text((x,y),text,font=ImageFont.truetype(str(root/'fonts/MiSans-Medium.ttf'),size),fill=color)

label(32,18,'霞鹜文楷   /   同尺寸采样对照',26,'#f7e6ce')
label(800,27,'21 像素字号    ·    2 倍显示模拟')
for j,(title,n,target) in enumerate([('A   当前图集',1,21),('B   2 倍采样',2,21),
        ('C   3 倍采样',3,21),('D   4 倍采样',4,21),('E   保留高清细节',4,42)]):
    y=72+j*126
    draw.line((32,y,1108,y),fill='#373e46')
    label(32,y+19,title,22,'#9ae3ce')
    label(32,y+61, f'{n*21} → {target} px' if j else '21 px 原始字形')
    font=ImageFont.truetype(str(face),21*n)
    for k,text in enumerate(['选择角色   挑战   收藏图鉴','以撒的结合   眼泪   触发概率   永恒之心']):
        pos=264
        for c in text:
            x,v,w,h,a,b,step,page,_=glyphs[ord(c)]
            if c!=' ':
                if j==0:
                    mask=pages[page].crop((x,v,x+w,v+h))
                else:
                    m=font.getmask(c,'L')
                    mask=Image.frombytes('L',m.size,bytes(m))
                    mask=mask.crop(mask.getbbox())
                    scale=target//21
                    mask=mask.resize((w*scale,h*scale),Image.Resampling.LANCZOS)
                    mask=mask.point(lambda t:max(0,min(255,round((t-100)*1.18+117))))
                mask=mask.resize((2*w,2*h),Image.Resampling.NEAREST)
                left,top=pos+2*a,y+12+52*k+2*b
                out.paste('white',(left,top,left+w*2,top+h*2),mask)
            pos+=2*step
        assert pos<out.width
out.save(root/'wenkai-sampling.png')
