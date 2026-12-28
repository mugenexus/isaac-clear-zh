from pathlib import Path
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

base = Path(__file__).resolve().parent
ui = Path('resources-repentogon/gfx/ui/main menu')
mods = Path('D:/SteamLibrary/steamapps/common/The Binding of Isaac Rebirth/mods')
source = mods/'rgon_cn_rep+_3630337418'/ui/'gamemenu.anm2'
target = base/'clear_zh'/ui
target.mkdir(parents=True, exist_ok=True)
root = ET.fromstring(source.read_bytes().rstrip(b'\0'))
sheets = root.find('Content/Spritesheets')
assert len(sheets)==4
ET.SubElement(sheets,'Spritesheet',Path='clearzh_menu.png',Id='4')
# Frame centers in the Chinese patch's local menu coordinates.
labels = {
    'Item1': [('新游戏',36,25,10)],
    'Item2': [('继续游戏',47,26,10),('继续游戏',47,26,10),('结束',25,28,10)],
    'Item3': [('联机模式',62,16,9)],
    'Item4': [('统计数据',46,23,10)],
    'Item5': [('选项',28,28,10)],
    'Item6': [('挑战',30,29,10)],
    'ModsText': [('模组',46,26,-12)]
}
atlas=Image.new('RGBA',(1024,1024),(54,39,45,0))
preview=Image.new('RGB',(790,890),'#eddfe3')
slot=0
for layer in root.findall('Content/Layers/Layer'):
    name=layer.get('Name')
    if name not in labels:
        continue
    frames=root.findall(".//LayerAnimation[@LayerId='%s']/Frame"%layer.get('Id'))
    assert len(frames)==len(labels[name])
    layer.set('SpritesheetId','4')
    for index,(frame,(text,cx,cy,angle)) in enumerate(zip(frames,labels[name])):
        w,h=[int(frame.get(k))*4 for k in ('Width','Height')]
        left,top=slot%2*512,slot//2*192
        slot+=1
        f=ImageFont.truetype(str(base/'fonts/LXGWWenKaiScreen.ttf'),160 if name!='ModsText' else 168)
        mask=Image.new('L',(800,300))
        ImageDraw.Draw(mask).text((400,150),text,font=f,anchor='mm',fill=255,stroke_width=3)
        mask=mask.rotate(angle,resample=Image.Resampling.BICUBIC)
        mask=mask.crop(mask.getbbox())
        mask=mask.resize((mask.width//2,mask.height//2),Image.Resampling.LANCZOS)
        dx,dy=cx*4-mask.width//2,cy*4-mask.height//2
        assert dx>0 and dy>0 and dx+mask.width<w and dy+mask.height<h,(text,dx,dy,mask.size)
        tile=Image.new('RGBA',mask.size,'#a4969d' if index==1 else '#38292f')
        tile.putalpha(mask)
        atlas.paste(tile,(left+dx,top+dy))
        px,py=[int(frame.get(k)) for k in ('XPivot','YPivot')]
        x,y=[int(frame.get(k)) for k in ('XPosition','YPosition')]
        if name=='ModsText':
            preview.paste(tile,(530,590),tile)
        elif name!='Item2' or index==1:
            preview.paste(tile,((x-px-165)*4+dx,(y-py-20)*4+dy),tile)
        for key,value in dict(XCrop=left,YCrop=top,Width=w,Height=h,XPivot=px*4,YPivot=py*4,XScale=25,YScale=25).items():
            frame.set(key,str(value))
assert slot==9
atlas.save(target/'clearzh_menu.png')
(target/'gamemenu.anm2').write_bytes(ET.tostring(root,encoding='utf-8')+b'\r\n\0\0')
preview.save(base/'menu-type.png')
