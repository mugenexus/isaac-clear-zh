from pathlib import Path
import xml.etree.ElementTree as ET
base=Path('D:/SteamLibrary/steamapps/common/The Binding of Isaac Rebirth/mods')
ui=Path('resources-repentogon/gfx/ui')
cn=base/'rgon_cn_rep+_3630337418'/ui
def get(name):
 p=Path('' if name=='pausescreen' else 'main menu')/(name+'.anm2')
 src=cn/p
 if not src.exists():src=Path('ui-source/extracted_resources/resources/gfx/ui')/p
 return p,ET.fromstring(src.read_bytes().rstrip(b'\0'))
def rect(f):return tuple(int(f.get(k)) for k in ('XCrop','YCrop','Width','Height'))
from PIL import Image,ImageFont,ImageDraw
from copy import deepcopy
from functools import lru_cache
out=Path('clear_zh')/ui
names=dict(zip(('01 02 03 04 05 06 07 08 09 10 11 12 13 00 15 16 17 18').split(),
               '以撒 抹大拉 该隐 犹大 夏娃 ??? 参孙 阿撒泻勒 拉撒路 伊甸 游魂 莉莉丝 店主 随机 亚玻伦 遗骸 伯大尼 雅各'.split()))
items={(0,544):'六面骰',(0,576):'美味的心',(112,848):'胶囊',(0,608):'幸运脚',(0,784):'回形针',
       (112,544):'彼列之书',(400,544):'死鸟',(112,576):'巴比伦大淫妇',(112,784):'剃刀片',(112,608):'大便',
       (272,544):'嗜血',(112,880):'小孩的心脏',(112,912):'贫血',(112,816):'木十字架',
       (0,880):'永恒六面骰',(0,816):'淫魔',(0,992):'恶魔受胎',(112,752):'木制镍币',
       (0,752):'商店钥匙',(136,992):'虚空',(256,576):'美德之书'}
altitems={(112,544):'更多选择',(256,576):'生命流失',(400,544):'美味的心',(400,576):'合成宝袋',
          (0,640):'合成宝袋',(0,608):'暗仪刺刀',(224,720):'暗影突袭',(112,784):'圣血吸管',
          (240,800):'召唤血团',(0,816):'便桶',(0,576):'狂怒！',(240,752):'不死不休',
          (0,848):'咯血症',(0,672):'生死轮回',(0,752):'生死逆转',(0,544):'道具更好',
          (352,992):'神圣卡',(0,880):'胎儿出击',(112,816):'格罗',(0,912):'天灾使者',
          (112,752):'所罗门魔典',(0,784):'孤魂哀歌'}
options=dict(zip('Controls SFX Music MapOpacity PenOpacity Fullscreen Filter Gamma Popups Language ActiveCam ExtraHUD HUDOffset Rumble ChangeController FoundHUD ChargeBars BulletVisibility AimLock TouchMode JacobEsauControl MultiplayerHUD StreamerMode PlayerSound PlayerOpacity PlayerColors EnableChat InputDelay'.split(),
'控制设置 音效 音乐 地图透明度 触控透明度 全屏显示 滤镜 亮度 弹窗大小 语言 动态镜头 道具显示 界面位置 手柄震动 更改控制器 属性显示 蓄力条 弹幕可见度 瞄准锁定 触控模式 雅各和以扫控制 联机界面 直播模式 玩家音量 玩家透明度 玩家颜色 启用聊天 输入延迟'.split()))
challenges=['漆黑一片','格调高雅','头部创伤','黑暗降临','坦克','太阳系','自杀之王','没舌头的猫','拆迁队','诅咒！','玻璃大炮','当生活充满酸涩','豆子！','尽在卡牌中','慢吞吞','技术宅','吃豆人','宿主','居家男人','返璞归真','超级超级超级大层','快如闪电！','蓝色炸弹人','花钱游玩','爱心满怀','我说了算！','脑子！','彩虹日！','俄南连击','守护者','本末倒置','愚人节','宝可囊','超级困难','乒乓','掏粪男孩','血腥玛丽','圣火洗礼','以撒的觉醒','重影幻视','异食游戏','烫手山芋','大显身手！','赤键救赎','']
ink='#38292f'
@lru_cache(None)
def font(size,hand):
 return ImageFont.truetype('fonts/'+('LXGWWenKaiScreen.ttf' if hand else 'MiSans-Demibold.ttf'),size*8)
def put(tile,text,box,size=16,angle=0,hand=True,color=ink,paper=None):
 x,y,w,h=[round(v*4) for v in box]
 if paper: ImageDraw.Draw(tile).rectangle((x,y,x+w-1,y+h-1),fill=paper)
 if not text:return
 f=font(size,hand)
 mask=Image.new('L',(int(f.getlength(text))+48,size*12))
 ImageDraw.Draw(mask).text((20,5),text,font=f,fill=255,stroke_width=2 if hand else 0)
 if angle:mask=mask.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
 mask=mask.crop(mask.getbbox())
 factor=min(.5,(w-3)/mask.width,(h-3)/mask.height)
 mask=mask.resize(tuple(max(1,round(d*factor)) for d in mask.size),Image.Resampling.LANCZOS)
 pos=(x+(w-mask.width)//2,y+(h-mask.height)//2)
 tile.paste(color,(*pos,pos[0]+mask.width,pos[1]+mask.height),mask)
def build(name):
 rel,r=get(name)
 dest=out/rel
 dest.parent.mkdir(parents=True,exist_ok=True)
 layers=r.find('Content/Layers')
 sheets=r.find('Content/Spritesheets')
 label='cz_'+name+'.png'
 sid=str(len(sheets))
 orig_sheet=None
 if name.startswith('character'):
  sp=cn/rel.with_suffix('.png')
  if not sp.exists():sp=Path('ui-source/extracted_resources/resources/gfx/ui')/rel.with_suffix('.png')
  if sp.exists():orig_sheet=Image.open(sp).convert('RGBA')
 ET.SubElement(sheets,'Spritesheet',Path=label,Id=sid)
 atlas=Image.new('RGBA',(2048,2048),(56,41,47,0))
 x=y=bottom=1
 cache={}
 for layer in list(layers):
  key=layer.get('Name')
  ischar=name.startswith('character')
  overlay=(ischar and key=='Background') or (name in ('pausescreen','optionsmenu','challengemenu') and key=='Paper')
  difficulty=name=='difficultywidget' and key.startswith('Text')
  if not overlay and not difficulty and key not in ['Name','Item Name','Item Name 2','Item Name 3','Option Name','Option Name 2','Titles','Stats1','MenuItems1','MenuItem2','MenuItem3','MenuItem4','Text','Menu Title']:continue
  if key=='Text' and name!='seedwidget':continue
  lid=layer.get('Id')
  partial=name=='charactermenualt' and key.startswith('Item Name') or key=='Titles' or difficulty
  if overlay or partial:
   new=str(len(layers))
   ET.SubElement(layers,'Layer',Name='ClearZH'+lid,Id=new,SpritesheetId=sid)
  else:layer.set('SpritesheetId',sid)
  for anim in r.findall('.//Animation'):
   la=anim.find("./LayerAnimations/LayerAnimation[@LayerId='%s']"%lid)
   if la is None:continue
   if overlay or partial:
    old=la
    la=deepcopy(la);la.set('LayerId',new);anim.find('LayerAnimations').append(la)
   for index,f in enumerate(la):
    u,v,w,h=rect(f)
    if partial:
     if difficulty:
      cut=[32,32,32,64][int(key[-1])-1]
      if cut==w:old[index].set('Visible','false')
      else:
       old[index].set('XCrop',str(u+cut))
       old[index].set('Width',str(w-cut))
       old[index].set('XPivot',str(int(f.get('XPivot'))-cut))
     elif (key=='Titles' and not challenges[index]) or (key!='Titles' and (u,v) not in altitems):
      f.set('Visible','false');continue
     else:old[index].set('Visible','false')
    if f.get('Visible')=='false' or w*h==0:
     f.attrib.update(XCrop='0',YCrop='0',Width='1',Height='1')
     continue
    a=anim.get('Name')
    tile=Image.new('RGBA',(w*4,h*4),(56,41,47,0))
    if overlay:
     if ischar:
      put(tile,'我是谁？',(198,30,79,28),23,2,paper='#e9dadf')
     elif name=='pausescreen':
      for t,b in [('游戏已暂停',(64,19,104,26)),('设置',(92,109,50,26)),('继续游戏',(72,135,94,26)),('退出游戏',(76,161,90,23))]:
       put(tile,t,b,20,2,paper='#c7b29a')
     elif (u,v)==(0,0):
      t,b={'optionsmenu':('设置',(75,12,72,29)),'statsmenu':('统计数据',(65,10,85,29)),'challengemenu':('待办列表',(84,14,82,22))}[name]
      put(tile,t,b,20,0,paper='#e9dadf')
     else:
      f.attrib.update(Visible='false',XCrop='0',YCrop='0',Width='1',Height='1');continue
    elif difficulty:
     t=['普通','困难','贪婪','困难贪婪！'][int(key[-1])-1]
     put(tile,t,(2,0,cut-2,22),15,-5)
    elif key=='Name':
     t=names[a[:2]]
     if a.startswith('18') and v==832:t='雅各和以扫'
     bb=orig_sheet.crop((u,v,u+w,v+h)).getbbox() if orig_sheet else None
     box=(bb[0],bb[1],bb[2]-bb[0],bb[3]-bb[1]) if bb else (2,1,min(w-3,len(t)*19+6),h-2)
     put(tile,t,box,20,3)
    elif key.startswith('Item Name'):
     t=(altitems if name.endswith('alt') else items).get((u,v),'')
     if not t and not name.endswith('alt'):raise ValueError((a,u,v))
     if not t:raise ValueError(('alt',a,u,v))
     bb=orig_sheet.crop((u,v,u+w,v+h)).getbbox() if orig_sheet else None
     box=(bb[0],bb[1],bb[2]-bb[0],bb[3]-bb[1]) if bb else (2,1,min(w-4,len(t)*16+8),h-2)
     put(tile,t,box,16,0,False)
    elif key.startswith('Option Name'):
     t=options[a]
     put(tile,t,(0,0,min(w,len(t)*15+4),h),15,0,False)
    elif key=='Titles':
     t=challenges[index]
     color=ink if index<20 or index>=35 else ('#63293a' if index<30 else '#28584b')
     put(tile,t,(4,1,min(w-5,len(t)*17+5),h-2),17,1,True,color)
    elif key=='Stats1':
     for k,t in enumerate(['死亡次数','发现道具数','妈妈击杀数','秘密解锁数']):
      put(tile,t,(9,2+19*k,66,18),13,0,False)
    elif key=='MenuItems1':
     for k,t in enumerate(['道具','结局']):put(tile,t,(7,29*k,51,29),21)
    elif key=='MenuItem3':put(tile,'成就',(8,0,58,31),21)
    elif key=='MenuItem2':put(tile,'怪物图鉴',(0,1,w,h-2),20,-90)
    elif key=='MenuItem4':put(tile,'额外数据',(0,1,w,h-2),20,-90)
    elif key=='Menu Title':put(tile,'菜单',(0,0,w,h),21,0,paper='#c7b29a')
    elif key=='Text':
     put(tile,'按',(12,1,22,27),17,-11)
     put(tile,'键',(70,11,24,26),17,-11)
     put(tile,'输入种子',(8,23,67,28),16,-11)
    else:raise ValueError(key)
    bounds=tile.getbbox()
    assert bounds,(name,key,a)
    bx,by,ex,ey=bounds
    tile=tile.crop(bounds)
    marker=(tile.size,tile.tobytes())
    if marker not in cache:
     if x+tile.width>=2048:x,y=1,bottom+2
     assert y+tile.height<2048
     atlas.paste(tile,(x,y));cache[marker]=(x,y)
     x+=tile.width+2;bottom=max(bottom,y+tile.height)
    xx,yy=cache[marker]
    for axis,off in [('X',bx),('Y',by)]:
     f.set(axis+'Pivot',str(int(f.get(axis+'Pivot'))*4-off))
     f.set(axis+'Scale',str(float(f.get(axis+'Scale'))/4))
    for k,z in dict(XCrop=xx,YCrop=yy,Width=tile.width,Height=tile.height).items():f.set(k,str(z))
 assert cache
 atlas.crop((0,0,2048,1<<bottom.bit_length())).save(dest.with_name(label))
 dest.write_bytes(ET.tostring(r,encoding='utf-8')+b'\r\n\0\0')
 print(name,len(cache),bottom)
if __name__=='__main__':
 for n in ['charactermenu','optionsmenu','statsmenu','challengemenu','pausescreen','seedwidget','charactermenualt','difficultywidget']:build(n)

