"""Печатный реквизит ярмарки. Все размеры макетов заданы в миллиметрах.

uv run --with reportlab==5.1.0 --with pypdf python docs/print/props/generate.py
"""
from pathlib import Path
import math, random, re, json
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import A4, landscape
from pypdf import PdfReader, PdfWriter

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
ASSETS=HERE/'assets'
OLD=HERE.parent/'noticeboard'
TMP=ROOT/'tmp/pdfs/props'
OUT=ROOT/'output/pdf/magic-fair-print-kit.pdf'
TMP.mkdir(parents=True,exist_ok=True)
for name,file in {'Marck':'MarckScript-Regular.ttf','Bad':'BadScript-Regular.ttf',
                  'Caveat':'Caveat-Medium.ttf','Plain':'PT_Serif-Web-Regular.ttf',
                  'Bold':'PT_Serif-Web-Bold.ttf'}.items():
    pdfmetrics.registerFont(TTFont(name,str(OLD/'fonts'/file)))
INK=HexColor('#38291F'); RED=HexColor('#75392D'); FAINT=HexColor('#95816B')
rng=random.Random(102631)
c=canvas.Canvas(str(TMP/'main.pdf'),pagesize=A4,pageCompression=1)
c.setTitle('Ярмарка украденной магии — полный печатный реквизит')
c.setAuthor('Andrew Piskunov')
page=1
manifest=[]
text_records=[]
image_sizes={}


def text(s,x,y,size=22,font='Marck',color=INK,angle=0,align='center',maxw=None):
    """Рукописный текст; x/y/maxw в мм, кегль в пунктах."""
    w=pdfmetrics.stringWidth(s,font,size)
    if maxw is not None: assert w<=maxw*mm,(page,s,w/mm,maxw)
    text_records.append({'page':page,'text':s})
    c.saveState();c.translate(x*mm,y*mm);c.rotate(angle);c.setFillColor(color)
    pos=-w/2 if align=='center' else (0 if align=='left' else -w)
    for token in re.findall(r'\S+\s*',s):
        c.saveState();c.translate(pos,rng.uniform(-.28,.28));c.rotate(rng.uniform(-.25,.25))
        c.setFillAlpha(rng.uniform(.88,.99) if font not in ('Plain','Bold') else 1)
        c.setFont(font,size);c.drawString(0,0,token);c.restoreState()
        pos+=pdfmetrics.stringWidth(token,font,size)
    c.restoreState()


def lines(ss,x,y,size=22,leading=10,font='Marck',angle=0,color=INK,align='center',maxw=175):
    for i,s in enumerate(ss):text(s,x,y-i*leading,size,font,color,angle+(.22 if i%2 else -.2),align,maxw)


def stroke(x1,y1,x2,y2,color=INK,width=.7,dash=False):
    c.saveState();c.setStrokeColor(color);c.setLineWidth(width)
    if dash:c.setDash(3,3)
    p=c.beginPath();p.moveTo(x1*mm,y1*mm)
    p.curveTo((x1+(x2-x1)*.3)*mm,(y1+(y2-y1)*.3+.18)*mm,
              (x1+(x2-x1)*.7)*mm,(y1+(y2-y1)*.7-.18)*mm,x2*mm,y2*mm)
    c.drawPath(p);c.restoreState()


def poly(points):
    p=c.beginPath();p.moveTo(points[0][0]*mm,points[0][1]*mm)
    for x,y in points[1:]:p.lineTo(x*mm,y*mm)
    p.close();return p


PAPER_BOXES=[(62,70,470,715),(560,75,970,710),(60,820,472,1455),(570,820,970,1455)]


def image_region(file,box,x,y,w,h,contain=False,multiply=False):
    file=Path(file)
    if str(file) not in image_sizes:
        with Image.open(file) as im:image_sizes[str(file)]=im.size
    iw,ih=image_sizes[str(file)];x0,y0,x1,y1=box
    if contain:
        scale=min(w/(x1-x0),h/(y1-y0));ww=(x1-x0)*scale;hh=(y1-y0)*scale
        x+=(w-ww)/2;y+=(h-hh)/2;w,h=ww,hh
    sx=w/(x1-x0);sy=h/(y1-y0)
    c.saveState();p=c.beginPath();p.rect(x*mm,y*mm,w*mm,h*mm);c.clipPath(p,stroke=0,fill=0)
    if multiply:c.setBlendMode('Multiply')
    c.drawImage(str(file),(x-x0*sx)*mm,(y-(ih-y1)*sy)*mm,iw*sx*mm,ih*sy*mm,mask='auto')
    c.restoreState()


def paper(x,y,w,h,kind=0,shape=None):
    """Фактура настоящей бумаги внутри физического контура детали."""
    if shape is None:
        rr=random.Random(int(x*11+y*7+w*3+h+kind*97))
        pts=[]
        for i in range(21):pts.append((x+i*w/20,y+rr.uniform(0,.5)))
        for i in range(1,21):pts.append((x+w-rr.uniform(0,.4),y+i*h/20))
        for i in range(1,21):pts.append((x+w-i*w/20,y+h-rr.uniform(0,.5)))
        for i in range(1,21):pts.append((x+rr.uniform(0,.4),y+h-i*h/20))
    else:pts=shape
    c.saveState();p=poly(pts);c.clipPath(p,stroke=0,fill=0)
    image_region(ASSETS/'paper-samples.png',PAPER_BOXES[kind%4],x,y,w,h)
    c.restoreState();c.setStrokeColor(HexColor('#B3A18A'));c.setLineWidth(.28);c.drawPath(p)


def atlas_boxes(file,cols,rows,names):
    with Image.open(file) as im:
        iw,ih=im.size;a=im.getchannel('A');pix=a.load();boxes={}
        for i,name in enumerate(names):
            col=i%cols;row=i//cols
            x0=int(col*iw/cols);x1=int((col+1)*iw/cols)
            y0=int(row*ih/rows);y1=int((row+1)*ih/rows)
            pts=[(x,y) for y in range(y0,y1) for x in range(x0,x1) if pix[x,y]>170]
            if pts:
                boxes[name]=(max(x0,min(p[0] for p in pts)-8),max(y0,min(p[1] for p in pts)-8),
                             min(x1,max(p[0] for p in pts)+9),min(y1,max(p[1] for p in pts)+9))
            else:boxes[name]=(x0,y0,x1,y1)
    return boxes


RELIC_NAMES=['crown','seed','flute','scale','wand','gem','ring','horn','feather','moon','drop','gate']
RELIC_BOXES=atlas_boxes(ASSETS/'relic-sketches.png',4,3,RELIC_NAMES)
BOT_NAMES=['wormwood','thistle','berries','mushroom','root','sage']
BOT_BOXES=atlas_boxes(ASSETS/'botany-sketches.png',3,2,BOT_NAMES)
OLD_BOXES={'dragon':(97,137,434,440),'shadow':(586,64,787,425),'alchemy':(948,129,1267,444),
           'dice':(93,540,401,817),'dust':(548,514,801,795),'support':(898,524,1285,812),
           'chest':(57,894,413,1151),'eye':(523,867,824,1136),'mirror':(1012,852,1177,1162)}


def art(name,x,y,w,h):
    if name in RELIC_BOXES:file=ASSETS/'relic-sketches.png';box=RELIC_BOXES[name]
    elif name in BOT_BOXES:file=ASSETS/'botany-sketches.png';box=BOT_BOXES[name]
    else:file=OLD/'assets/simple-ink-atlas.png';box=OLD_BOXES[name]
    image_region(file,box,x-w/2,y-h/2,w,h,True,True)


def end(title):
    global page
    manifest.append({'page':page,'title':title})
    c.showPage();page+=1;c.setPageSize(A4)


def cross(x,y):
    stroke(x-2,y,x+2,y,FAINT,.4);stroke(x,y-2,x,y+2,FAINT,.4)


def hole(x,y,r=1.5):
    c.setStrokeColor(FAINT);c.setLineWidth(.4);c.circle(x*mm,y*mm,r*mm,fill=0,stroke=1)


# 1. Служебный лист остаётся у организатора.
text('Ярмарка украденной магии',105,275,30,'Marck')
text('Общий комплект · 56 листов A4 · редакция 2',105,260,13,'Plain')
rows=[('2–3','Указатели и отдельные стрелки'),('4','Вывеска таверны'),('5','Этикетки трёх ингредиентов'),
      ('6','Бирки для свёртков и заказов'),('7–8','Два листа травника'),('9–10','Карта, две части'),
      ('11–12','Четыре страницы рабочего блокнота'),('13','Восемь бирок реликвий'),('14–15','Обёртки и пакетики'),
      ('16','Печати и пломбы'),('17','Лист старой заставы'),('18–19','Пять маленьких табличек'),
      ('20–36','Семнадцать именных конвертов'),('37–40','Шаблон крыла, четыре части'),
      ('41–42','Бестиарий: лапа, глаз и крыло'),('43–44','Старая застава и портреты для розыска'),
      ('45–47','Три рисованные вывески'),('48–49','Каталог диковин и шаблоны следов'),
      ('50–51','Звёздная карта и таверная сценка'),('52–54','Три обложки небольших книг'),
      ('55–56','Четыре рисованных вкладыша в письма')]
for i,(num,label) in enumerate(rows):
    yy=243-i*6;text(num,17,yy,10,'Bold',align='left');text(label,42,yy,10,'Plain',align='left',maxw=152)
lines(['Печатайте только нужные страницы: A4, одна сторона, масштаб 100%.',
       'Для крыла и обложек включите автоматический выбор ориентации.',
       'Матовая бумага 90–120 г/м²; для бирок можно взять 160–200 г/м².',
       'Вырезайте по внешнему контуру. Пунктир обозначает сгиб.',
       'Конверт положите печатью вниз. Согните бока, низ и верх.',
       'Клей наносите на боковые нахлёсты, не внутрь кармана.',
       'Карта: совместите кресты и рисунок, нахлёст 10 мм.',
       'Крыло: соберите 2 × 2 листа по меткам А1, А2 / Б1, Б2.',
       'Перенесите внешний контур на чёрную бумагу и вырежьте.',
       'Рисунок крыла в собранном виде около 50 × 33 см.',
       'Карта, травник и заметки — декорации, не новые игровые правила.',
       'Конверты подписаны именами персонажей; личных секретов здесь нет.',
       'Обложки: книга 130 × 190 мм, корешок 16 мм; крепить к бумажной обёртке.',
       'Прежние объявления вынесены в отдельный PDF «Объявления v1».'],
      17,107,9,5.5,'Plain',align='left',maxw=177)
stroke(18,22,118,22,INK,.6);stroke(18,20,18,24);stroke(118,20,118,24)
text('Контрольная линия: 100 мм',128,21,9,'Plain',align='left',maxw=69)
end('Инструкция и состав')


# 2–3. Четыре вывески и стрелки, направление можно выбрать на месте.
signs=[(['К торговым','рядам'],'Обмены и диковины','crown'),(['Мастерская'],'Заказы принимаются','alchemy'),
       (['Таверна'],'У брода','dice'),(['Старая застава'],'Дальше — пешком','gate')]
for batch in range(2):
    for j in range(2):
        title,sub,icon=signs[batch*2+j];yy=164-j*120
        paper(15,yy,180,107,(batch*2+j)%4)
        art(icon,42,yy+54,30,35)
        lines(title,121,yy+70,34,16,'Marck',angle=-.8,maxw=130)
        text(sub,121,yy+27,21,'Caveat',angle=.6,maxw=127)
    for j in range(4):
        xx=18+j*47;paper(xx,17,40,17,2)
        if j%2:stroke(xx+7,25,xx+32,25,width=2);stroke(xx+7,25,xx+16,30,width=2);stroke(xx+7,25,xx+16,20,width=2)
        else:stroke(xx+7,25,xx+32,25,width=2);stroke(xx+32,25,xx+23,30,width=2);stroke(xx+32,25,xx+23,20,width=2)
    end(f'Указатели {batch+1}')


# 4. Большая таверенная вывеска.
paper(12,18,186,261,2)
text('Таверна',105,237,59,'Marck',angle=-1)
text('у брода',105,210,48,'Bad',angle=.7)
art('dice',105,148,62,58)
lines(['Еда найдётся.', 'Собеседник — тоже.'],105,97,31,16,'Marck',angle=-.7)
stroke(42,65,170,67,FAINT)
lines(['Еда и питьё', 'игровой силы не имеют.'],105,48,20,11,'Caveat')
end('Вывеска таверны')


# 5. Три большие и три малые этикетки, круглые наклейки для крышек.
ingredients=[('Пепел феникса','feather','Сухой сбор · № 12','Беречь от сырости'),
             ('Лунная пыль','moon','Мелкий помол · № 7','Плотно закрывать'),
             ('Роса междумирья','drop','Утренний сбор · № 3','Хранить в тени')]
for i,(name,icon,batch,note) in enumerate(ingredients):
    yy=202-i*84;paper(12,yy,112,74,i)
    text(name,68,yy+57,24,'Marck',maxw=104)
    art(icon,35,yy+28,24,28)
    lines([batch,note],82,yy+33,16,10,'Caveat',maxw=68)
    paper(133,yy+37,65,37,i)
    parts={'Пепел феникса':['Пепел','феникса'],'Лунная пыль':['Лунная пыль'],'Роса междумирья':['Роса','междумирья']}[name]
    lines(parts,165.5,yy+61,19,9,'Marck',maxw=59)
    pts=[(165.5+14*math.cos(a*math.tau/48),yy+17+14*math.sin(a*math.tau/48)) for a in range(48)]
    paper(151.5,yy+3,28,28,i,pts);art(icon,165.5,yy+17,19,19)
end('Этикетки ингредиентов')


# 6. Шестнадцать подвесных бирок.
tag_texts=[['Стекло'],['Беречь','от сырости'],['Не трясти'],['Заказ','оплачен'],
           ['До прихода','владельца','не вскрывать'],['Хрупкое'],['Для мастера'],['Продано'],
           ['Оставлено','на хранение'],['Проверить','при получении'],['Лично','в руки'],['Не потерять'],
           ['Образец'],['Без сдачи'],['Заказ № ____'],['Владелец:','__________']]
for i,ss in enumerate(tag_texts):
    col=i%4;row=i//4;x=12+col*48;y=217-row*66;w=42;h=56
    pts=[(x+5,y),(x+w-5,y),(x+w,y+5),(x+w,y+h-8),(x+w-7,y+h),(x+7,y+h),(x,y+h-8),(x,y+5)]
    paper(x,y,w,h,i%4,pts);hole(x+w/2,y+h-6,1.2)
    lines(ss,x+w/2,y+32+(len(ss)-1)*4,16,9,'Caveat' if i%2 else 'Marck',maxw=36)
end('Бирки для свёртков')


# 7–8. Травник с наблюдениями, без рецептов и новых эффектов.
herbs=[('Полынь у старой дороги','wormwood',['Лист рассечён, край светлее середины.', 'В пучке сохнет быстрее, чем на полке.'], 'Рисовал с верхней ветки.'),
       ('Чертополох','thistle',['На рисунке колючек меньше, чем в жизни.', 'Собирать в мешок, а не в карман.'], 'В прошлый раз забыл.'),
       ('Ягодная ветка','berries',['Три ягоды на одной короткой ножке.', 'Название спросить у травницы.'], 'Пока оставить без подписи.'),
       ('Гриб у пня','mushroom',['Шляпка кривая, ножка согнута к свету.', 'Записан для сравнения образцов.'], 'Перерисовать снизу.')]
for k in range(2):
    paper(13,15,184,267,3 if k==0 else 0)
    text('Из полевой тетради',111,263,27,'Bad',angle=-.5,maxw=160)
    for j in range(2):
        name,icon,notes,aside=herbs[k*2+j];yy=140-j*113
        text(name,110,yy+99,23,'Marck',maxw=157)
        art(icon,58,yy+52,48,73)
        # Короткие наблюдения справа от зарисовки.
        if k==0 and j==0:ss=['Лист рассечён,','край светлее середины.','В пучке сохнет быстрее,','чем на полке.']
        elif k==0:ss=['На рисунке колючек','меньше, чем в жизни.','Собирать в мешок,','а не в карман.']
        elif j==0:ss=['Три ягоды на одной','короткой ножке.','Название спросить','у травницы.']
        else:ss=['Шляпка кривая,','ножка согнута к свету.','Записан для сравнения','образцов.']
        lines(ss,139,yy+73,20,11,'Caveat',align='center',maxw=95)
        text(aside,112,yy+7,18,'Marck',RED,angle=1.6,maxw=159)
    end(f'Травник {k+1}')


# 9–10. Карта 370 × 267 мм, две части с общим участком 10 мм.
def map_master():
    paper(0,0,370,267,0)
    text('Брод и старая дорога',185,244,37,'Marck',angle=-.5,maxw=330)
    image_region(ASSETS/'ford-map.png',(0,0,1774,887),16,53,338,169,True,True)
    text('Пепельные холмы',291,223,22,'Marck',angle=1,maxw=120)
    text('Старая застава',254,153,24,'Caveat',angle=-1,maxw=125)
    text('Брод',167,116,23,'Bad',angle=3,maxw=50)
    text('Лес у дороги',74,48,23,'Marck',angle=-1,maxw=110)
    text('Таверна у брода',300,55,22,'Caveat',maxw=110)
    text('Дорогу рисовал по памяти.',183,24,22,'Marck',angle=-1,maxw=220)
    for yy in [9,258]:cross(185,yy)
for col in range(2):
    c.saveState();p=c.beginPath();p.rect(10*mm,15*mm,190*mm,267*mm);c.clipPath(p,stroke=0,fill=0)
    c.translate((10-col*180)*mm,15*mm)
    # Обе половины должны иметь одинаковые чернила и положение слов в нахлёсте.
    prior_rng=rng.getstate();rng.seed(771);map_master();rng.setstate(prior_rng)
    c.restoreState()
    text(f'Карта · {"левая" if col==0 else "правая"} часть · нахлёст 10 мм',105,7,9,'Plain',color=FAINT)
    end(f'Карта: часть {col+1}')


# 11–12. Четыре страницы рабочего блокнота, по две на лист.
notebooks=[('О стеклянных сосудах','alchemy',['Снова треснуло.', 'В следующий раз брать','толстое стекло.'], 'Пробку привязать ниткой.'),
           ('Что оставить на столе','wand',['Перо, лупу, чистую тряпку.', 'Медную проволоку убрать','в отдельный свёрток.'], 'Ножницы опять унесли.'),
           ('Сушильная полка','root',['Корни лежали слишком тесно.', 'Развесить по одному.', 'Подписать каждый пучок.'], 'Не доверять памяти.'),
           ('Образцы камня','gem',['Этот тяжелее, чем кажется.', 'Мягкую прокладку заменить.', 'Крышка должна закрываться.'], 'Нарисовать ещё раз.')]
for k in range(2):
    for j in range(2):
        title,icon,ss,note=notebooks[k*2+j];yy=154-j*141
        paper(14,yy,182,129,3 if j==0 else 0)
        text(title,107,yy+108,28,'Bad',angle=.5,maxw=164)
        art(icon,55,yy+62,44,53)
        lines(ss,136,yy+80,22,13,'Caveat',maxw=106)
        text(note,108,yy+22,23,'Marck',RED,angle=-1.6,maxw=164)
    end(f'Рабочие записи {k+1}')


# 13. Бирки восьми реликвий основного состава. Без секретов владельцев.
relics=[('Корона пепла','crown'),('Семя леса','seed'),('Костяная флейта','flute'),('Серебряная чешуя','scale'),
        ('Медный жезл','wand'),('Изумрудный глаз','gem'),('Клятвенный перстень','ring'),('Лунный рог','horn')]
for i,(name,icon) in enumerate(relics):
    x=13+(i%2)*96;y=217-(i//2)*66
    paper(x,y,88,57,i%4);hole(x+8,y+49)
    art(icon,x+44,y+33,32,31)
    text(name,x+44,y+9,19,'Marck',maxw=80)
end('Бирки реликвий')


# 14. Ленты для упаковки и этикетки зелий.
for i in range(3):
    yy=225-i*48;paper(13,yy,184,36,i%3)
    text('Защитный талисман',105,yy+20,25,'Marck',maxw=170)
    text('Работа мастерской у брода',105,yy+7,16,'Caveat',maxw=170)
for i in range(4):
    x=13+(i%2)*96;y=22+(i//2)*48;paper(x,y,88,39,i%2)
    lines(['Очищающее зелье','Готовый заказ'],x+44,y+24,21,12,'Marck',maxw=80)
end('Обёртки талисманов и этикетки зелий')


# 15. Два складываемых бумажных пакетика 70 × 55 мм.
def packet(x,y,title,icon):
    # Центральный перед, боковые клапаны и два перекрывающихся задних клапана.
    pts=[(x,y+40),(x-13,y+49),(x-13,y+86),(x,y+95),(x+10,y+126),(x+60,y+126),
         (x+70,y+95),(x+83,y+86),(x+83,y+49),(x+70,y+40),(x+60,y),(x+10,y)]
    paper(x-13,y,96,126,2,pts)
    for a,b,d,e in [(x,y+40,x+70,y+40),(x,y+95,x+70,y+95),(x,y+40,x,y+95),(x+70,y+40,x+70,y+95)]:stroke(a,b,d,e,FAINT,.45,True)
    art(icon,x+35,y+72,22,24)
    text(title,x+35,y+50,22,'Marck',maxw=66)
packet(25,143,'Фокус силы','gem')
packet(115,12,'Камень облика','gem')
lines(['Сложить по пунктиру.', 'Боковые клапаны внутрь,', 'затем нижний и верхний.', 'Проклеить боковые нахлёсты.'],
      145,246,10,6,'Plain',maxw=83)
lines(['Пакет в сборе:', '70 × 55 мм.'],57,65,11,7,'Plain',maxw=80)
end('Пакетики Фокуса и Камня облика')


# 16. Печати на бумажных кружках и узкие пломбы.
for i in range(12):
    x=42+(i%3)*63;y=252-(i//3)*48;r=18
    pts=[(x+r*math.cos(a*math.tau/64),y+r*math.sin(a*math.tau/64)) for a in range(64)]
    paper(x-r,y-r,2*r,2*r,i%3,pts)
    c.setStrokeColor(RED);c.setLineWidth(1)
    for start,extent in [(9,128),(142,106),(259,89)]:c.arc((x-15)*mm,(y-15)*mm,(x+15)*mm,(y+15)*mm,start,extent)
    icon=['gate','crown','alchemy'][i%3];art(icon,x,y+3,15,15)
    text(['У брода','Ярмарка','Мастерская'][i%3],x,y-10,10,'Marck',RED,maxw=30)
for j in range(4):
    x=14+j*48;paper(x,17,41,49,0)
    c.saveState();c.translate((x+20.5)*mm,41.5*mm);c.rotate(90)
    text('Опечатано',0,0,17,'Marck',RED,maxw=43);c.restoreState()
    for yy in [23,58]:stroke(x+6,yy,x+35,yy,RED,.6)
end('Печати и пломбы')


# 17. Нейтральная вывеска места без раскрытия тайных записей.
paper(14,17,182,263,3)
lines(['Старая', 'застава'],105,240,45,25,'Bad',maxw=165)
art('gate',105,143,77,69)
lines(['Обвалившаяся стена.', 'Каменные плиты.', 'Следы старых линий.'],105,84,28,17,'Marck',angle=-.6)
end('Старая застава')


# 18–19. Пять маленьких табличек.
small=[(['Отражениям вход','только с владельцем.'],'mirror'),(['Невидимые товары.','Руками не трогать.'],'eye'),
       (['Не открывать.','Предыдущий открывший','внутри.'],'chest'),
       (['Мастер отошёл.','Если вернётся другим —','не удивляйтесь.'],'alchemy'),
       (['Проверьте, все ли ваши тени','уходят с вами.'],'shadow')]
for k,indices in enumerate([[0,1,2],[3,4]]):
    for j,idx in enumerate(indices):
        ss,icon=small[idx];h=83 if k==0 else 126;y=(197-j*92) if k==0 else (157-j*142)
        paper(14,y,182,h,idx%4);art(icon,44,y+h/2,34,min(41,h-20))
        lines(ss,126,y+h/2+((len(ss)-1)*7),24,14,'Marck',angle=(-1 if j%2 else .6),maxw=127)
    end(f'Маленькие таблички {k+1}')


# 20–36. Конверты с именами всех 17 персонажей, готовый размер 120 × 85 мм.
names=['Серафина','Брам','Туман','Вельда','Грета','Никс','Эльмар','Ада','Корвин',
       'Грим','Лира','Клёпа','Руф','Ива','Мирон','Астра','Сив']
icons=['crown','seed','shadow','wand','sage','ring','gate','drop','feather','crown','flute','gem','horn','berries','eye','moon','scale']
for i,(name,icon) in enumerate(zip(names,icons)):
    pts=[(45,105),(15,120),(15,175),(45,190),(65,240),(145,240),(165,190),
         (195,175),(195,120),(165,105),(150,40),(60,40)]
    paper(15,40,180,200,i%4,pts)
    for a,b,d,e in [(45,105,165,105),(45,190,165,190),(45,105,45,190),(165,105,165,190)]:stroke(a,b,d,e,FAINT,.4,True)
    art(icon,105,173,20,22)
    text(name,105,143,37,'Marck' if i%3 else 'Bad',angle=-.5,maxw=107)
    text('Лично в руки',105,121,20,'Caveat',maxw=108)
    c.saveState();c.translate(105*mm,216*mm);c.rotate(180)
    text('Ярмарка у брода',0,0,17,'Caveat',maxw=87);c.restoreState()
    text(f'{name} · конверт 120 × 85 мм',105,274,12,'Plain',color=FAINT,maxw=180)
    text('Вырезать по контуру. Сгибать по пунктиру печатью наружу.',105,22,9,'Plain',color=FAINT,maxw=180)
    end('Конверт: '+name)


# 37–40. Крыло 2 × 2 на альбомных A4. Лишь контур, чтобы не тратить чёрные чернила.
def wing_path():
    p=c.beginPath();p.moveTo(25*mm,20*mm);p.lineTo(110*mm,170*mm)
    p.curveTo(145*mm,225*mm,220*mm,300*mm,300*mm,330*mm)
    p.curveTo(355*mm,348*mm,455*mm,352*mm,520*mm,340*mm)
    p.curveTo(435*mm,304*mm,430*mm,232*mm,480*mm,220*mm)
    p.curveTo(390*mm,238*mm,340*mm,170*mm,380*mm,100*mm)
    p.curveTo(300*mm,168*mm,240*mm,100*mm,250*mm,38*mm)
    p.curveTo(175*mm,105*mm,100*mm,76*mm,25*mm,20*mm);p.close();return p
for row,col,label in [(1,0,'А1'),(1,1,'А2'),(0,0,'Б1'),(0,1,'Б2')]:
    c.setPageSize(landscape(A4))
    c.saveState();p=c.beginPath();p.rect(10*mm,10*mm,277*mm,190*mm);c.clipPath(p,stroke=0,fill=0)
    c.translate((10-col*267)*mm,(10-row*180)*mm)
    c.setStrokeColor(INK);c.setLineWidth(1.2);c.drawPath(wing_path(),stroke=1,fill=0)
    for xx,yy in [(272,20),(272,185),(272,350),(20,185),(520,185)]:cross(xx,yy)
    c.restoreState()
    text(f'Крыло · {label} · масштаб 100% · нахлёст 10 мм',148.5,204,9,'Plain',color=FAINT,maxw=265)
    # Рамка задаёт границу области совмещения, за ней белое поле принтера.
    c.saveState();c.setDash(1,4);c.setStrokeColor(FAINT);c.setLineWidth(.25)
    c.rect(10*mm,10*mm,277*mm,190*mm);c.restoreState()
    end('Шаблон крыла: '+label)

assert page==41,(page,manifest)
from illustrations_v2 import append_illustrations
append_illustrations(globals())
assert page==57,(page,manifest)
c.save()
writer=PdfWriter();writer.append(str(TMP/'main.pdf'))
writer.add_metadata({'/Title':'Ярмарка украденной магии — полный печатный реквизит',
                     '/Author':'Andrew Piskunov','/Subject':'Редакция 2: 56 листов A4; прежние объявления вынесены в отдельную v1'})
OUT.parent.mkdir(parents=True,exist_ok=True)
with OUT.open('wb') as f:writer.write(f)
(HERE/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
(TMP/'text-records.json').write_text(json.dumps(text_records,ensure_ascii=False,indent=2))
print(OUT);print('Страниц:',len(PdfReader(OUT).pages))
