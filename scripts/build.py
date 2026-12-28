from pathlib import Path
import struct
import sys
from PIL import Image, ImageFont, ImageFilter
from fontTools.ttLib import TTFont

source = Path('extracted_resources/resources.zh/font')
dest = Path('clear_zh/resources/font')
dest.mkdir(parents=True, exist_ok=True)
record = struct.Struct('<I4H3hBB')

def read(p):
    data = bytearray(p.read_bytes())
    assert data[:4] == b'BMF\x03'
    blocks = {}
    i = 4
    while i < len(data):
        tag, n = struct.unpack_from('<BI', data, i)
        i += 5
        blocks[tag] = memoryview(data)[i:i+n]
        i += n
    pages = [Image.open(p.parent / name.decode()).convert('RGBA')
             for name in bytes(blocks[3]).rstrip(b'\0').split(b'\0')]
    return data, blocks, pages, list(record.iter_unpack(blocks[4]))

def sample(rows, pages, scale=1):
    table = {r[0]:r for r in rows}
    im = Image.new('RGB',(round(540/scale),round(34/scale)),'#32282a')
    pos = 4
    for c in '以撒的结合 攻击力+1 眼泪射速 触发概率':
        _,x,y,w,h,a,b,step,k,_ = table[ord(c)]
        tile = pages[k].crop((x,y,x+w,y+h))
        im.paste(tile,(pos+a,3+b),tile)
        pos += step
    return im.resize((540,34),Image.Resampling.LANCZOS)

preview = Image.new('RGB',(1080,170))
eid = Path('D:/SteamLibrary/steamapps/workshop/content/250900/836319872/resources/font/eid_cn_alt.fnt')
for j,p in enumerate(sorted(source.glob('*.fnt'))+[eid,eid]):
    banner = j==5
    if '--eid-only' in sys.argv and p!=eid:
        continue
    data, blocks, original, rows = read(p)
    size = [17,19,26,21,34,42][j]
    path = 'fonts/' + ['MiSans-Demibold.ttf','MiSans-Demibold.ttf','LXGWWenKaiScreen.ttf',
                       'LXGWWenKaiScreen.ttf','MiSans-Medium.ttf','LXGWWenKaiScreen.ttf'][j]
    font = ImageFont.truetype(path,size*2,layout_engine=ImageFont.Layout.BASIC)
    cmap = TTFont(path,fontNumber=0).getBestCmap()
    marks = '，。！？：；、（）《》【】“”‘’…％＋－'
    missing = (set(map(ord,marks)) & cmap.keys()) - {r[0] for r in rows}
    if missing:
        rows.extend((cp,0,0,0,0,0,0,0,0,15) for cp in missing)
        rows.sort(key=lambda r:r[0])
        blocks[4] = bytearray(len(rows)*record.size)
    line = [19,21,28,23,42,50][j]
    oldline = struct.unpack_from('<H',blocks[2])[0]
    struct.pack_into('<H',blocks[2],0,line)
    width = 2048 if j<2 else 4096
    name_out = p.name
    if banner:
        name_out = 'clearzh_title.fnt'
        blocks[3] = b''.join(f'clearzh_title_{i}.png\0'.encode() for i in range(3))
        struct.pack_into('<H',blocks[2],8,3)
    elif p==eid:
        name_out = 'clearzh.fnt'
        blocks[3][:] = b'clearzh_hd_0.png\0clearzh_hd_1.png\0'
    struct.pack_into('<HH',blocks[2],4,width,2048)
    pages = [Image.new('RGBA',(width,2048),(255,255,255,0)) for _ in range(3 if banner else len(original))]
    x=y=1
    page=bottom=count=0
    for i,(cp,u,v,w,h,a,b,step,k,ch) in enumerate(rows):
        latin = 33<=cp<=126
        punctuation = chr(cp) in marks
        if (0x3400<=cp<=0x9fff or latin or punctuation) and cp in cmap:
            mask = font.getmask(chr(cp),'L')
            alpha = Image.frombytes('L',mask.size,bytes(mask))
            box = alpha.getbbox()
            assert box
            alpha = alpha.crop(box)
            # Keep punctuation and short strokes on the same baseline as the ideographs.
            left,y0 = font.getbbox(chr(cp),anchor='ls')[:2]
            top = round((line-size)/2 + size*.84 + (y0+box[1])/2)
            alpha = alpha.resize(tuple((v+1)//2 for v in alpha.size),Image.Resampling.LANCZOS)
            alpha = alpha.point(lambda t:max(0,min(255,round((t-100)*1.18+117))))
            w,h = alpha.size
            tile = Image.new('RGBA',(w,h),'white')
            tile.putalpha(alpha)
            step = max(w+1,round(font.getlength(chr(cp))/2)) if latin else max(size,w+1)
            a,b = (step-w)//2,max(0,min(line-h,top))
            if punctuation:
                a = max(0,min(step-w,(left+box[0])//2))
            if p==eid:
                tile = Image.new('RGBA',(w+4,h+4),'black')
                edge = Image.new('L',tile.size)
                edge.paste(alpha,(2,2))
                tile.putalpha(edge.filter(ImageFilter.MaxFilter(5)))
                tile.paste('white',(0,0,*tile.size),edge)
                w,h = tile.size
                step = max(w-2,round(font.getlength(chr(cp))/2)) if latin else size+2
                a,b = (step-w)//2,max(0,min(line-h,top-2))
                if punctuation:
                    a = max(-2,min(step-w,(left+box[0])//2-2))
                assert h<=line and w<=step+4
            count+=1
        else:
            tile = original[k].crop((u,v,u+w,v+h))
            if p==eid:
                w,h,a,b,step = w*2,h*2,a*2,b*2,step*2
                if w and h:
                    tile = tile.resize((w,h),Image.Resampling.NEAREST)
                b += (line-oldline*2)//2
            else:
                b += (line-oldline)//2
        if x+w>=width:
            x,y=1,bottom+1
        if y+h>=2048:
            page+=1
            x=y=1
            bottom=0
        pages[page].paste(tile,(x,y))
        record.pack_into(blocks[4],i*record.size,cp,x,y,w,h,a,b,step,page,ch)
        x+=w+1
        bottom=max(bottom,y+h)
    assert count >= (7000 if p==eid else 20000)
    for name,im in zip(bytes(blocks[3]).rstrip(b'\0').split(b'\0'),pages):
        im.save(dest/name.decode().lower(),compress_level=2)
    (dest/name_out).write_bytes(b'BMF\x03'+b''.join(
        struct.pack('<BI',tag,len(body))+bytes(body) for tag,body in blocks.items()))
    _,_,images,new = read(dest/name_out)
    assert [r[0] for r in new]==[r[0] for r in rows]
    assert all(x+w<=images[k].width and y+h<=images[k].height for _,x,y,w,h,_,_,_,k,_ in new)
    if banner:
        supported = ''.join(chr(r[0]) for r in new if r[0]>=128 and r[3] and r[4] and r[0]<=0x9fff or 0xff01<=r[0]<=0xff5e)
        (dest.parents[1]/'clearzh_chars.lua').write_text('return [['+supported+']]\n',encoding='utf8')
        print(name_out,count,page,bottom)
        continue
    _,_,oldpages,oldrows = read(Path('backup-before-E/resources/font')/name_out)
    preview.paste(sample(oldrows,oldpages,.375 if p==eid else 1),(0,j*34))
    preview.paste(sample(new,images,.375 if p==eid else 1),(540,j*34))
    print(p.name,count,page,bottom,flush=True)
if '--eid-only' not in sys.argv:
    preview.resize((2160,340),Image.Resampling.NEAREST).save('compare.png')
