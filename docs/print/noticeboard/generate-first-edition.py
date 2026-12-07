"""Печатная доска ярмарки. Запуск: uv run --with reportlab python docs/print/noticeboard/generate.py"""
from pathlib import Path
import math
import random

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parents[3]
FONTS = Path(__file__).parent / 'fonts'
OUT = ROOT / 'output/pdf/magic-fair-noticeboard-first-edition.pdf'
for name, file in {
    'Display': 'RuslanDisplay-Regular.ttf', 'Serif': 'PT_Serif-Web-Regular.ttf',
    'Bold': 'PT_Serif-Web-Bold.ttf', 'Italic': 'PT_Serif-Web-Italic.ttf',
    'Hand': 'MarckScript-Regular.ttf',
}.items():
    pdfmetrics.registerFont(TTFont(name, str(FONTS / file)))

INK = HexColor('#30271F')
RED = HexColor('#80382F')
GREEN = HexColor('#4C5742')
FAINT = HexColor('#B3A189')
W, H = A4
OUT.parent.mkdir(parents=True, exist_ok=True)
c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
c.setTitle('Ярмарка украденной магии — объявления для печати')
c.setAuthor('Andrew Piskunov')
c.setSubject('Десять объявлений и бланк заказа. Семь листов A4.')
rng = random.Random(311026)


def line(x1, y1, x2, y2, color=INK, width=1):
    c.setStrokeColor(color); c.setLineWidth(width)
    c.line(x1, y1, x2, y2)


def path(points, fill=None, width=1.2, color=INK, close=True):
    p = c.beginPath(); p.moveTo(*points[0])
    for pt in points[1:]: p.lineTo(*pt)
    if close: p.close()
    c.setLineWidth(width); c.setStrokeColor(color)
    if fill: c.setFillColor(fill)
    c.drawPath(p, stroke=1, fill=bool(fill))


def text(s, x, y, size=18, font='Serif', color=INK, align='center', maxw=None):
    if maxw is not None:
        assert pdfmetrics.stringWidth(s, font, size) <= maxw, (s, size, maxw)
    c.setFillColor(color); c.setFont(font, size)
    {'center': c.drawCentredString, 'left': c.drawString, 'right': c.drawRightString}[align](x, y, s)


def lines(ss, x, y, size=18, leading=26, font='Serif', color=INK, align='center', maxw=475):
    for i, s in enumerate(ss): text(s, x, y-i*leading, size, font, color, align, maxw)


def diamond(x, y, r=4, color=INK):
    path([(x-r,y),(x,y+r),(x+r,y),(x,y-r)],fill=color,color=color,width=.5)


def rule(x, y, w, color=INK):
    line(x-w/2,y,x-13,y,color,.7); line(x+13,y,x+w/2,y,color,.7)
    diamond(x,y,3,color)
    line(x-w/2,y-3,x-w/2+30,y-3,color,.35)
    line(x+w/2-30,y-3,x+w/2,y-3,color,.35)


def star(x,y,r=9,color=INK):
    line(x-r,y,x+r,y,color,.7); line(x,y-r,x,y+r,color,.7)
    line(x-r*.4,y-r*.4,x+r*.4,y+r*.4,color,.5)
    line(x-r*.4,y+r*.4,x+r*.4,y-r*.4,color,.5)


def paper(y, h, seed, tone='#F6F0DF', border='plain'):
    """Лист с неровным краем; все листы отступают от края A4 на 10 мм."""
    rr = random.Random(seed); x=29; w=W-58
    pts=[]
    for i in range(55): pts.append((x+i*w/54,y+rr.uniform(0,2.4)))
    for i in range(1,70): pts.append((x+w-rr.uniform(0,2),y+i*h/69))
    for i in range(1,55): pts.append((x+w-i*w/54,y+h-rr.uniform(0,2.4)))
    for i in range(1,70): pts.append((x+rr.uniform(0,2),y+h-i*h/69))
    path(pts,HexColor(tone),.45,HexColor('#C5B69D'))
    c.setFillColor(HexColor('#DFD2B8'))
    for _ in range(int(h*1.6)):
        px=rr.uniform(x+4,x+w-4); py=rr.uniform(y+4,y+h-4)
        c.circle(px,py,rr.uniform(.10,.35),fill=1,stroke=0)
    for _ in range(32):
        px=rr.uniform(x+5,x+w-5); py=rr.uniform(y+5,y+h-5)
        line(px,py,px+rr.uniform(1,5),py+rr.uniform(-.3,.3),HexColor('#DED2BB'),.18)
    if border=='double':
        c.setStrokeColor(INK); c.setLineWidth(1.25); c.rect(x+12,y+12,w-24,h-24)
        c.setLineWidth(.4); c.rect(x+16,y+16,w-32,h-32)
        for xx in [x+16,x+w-16]:
            for yy in [y+16,y+h-16]: diamond(xx,yy,4)
    if border=='corner':
        for xx, dx in [(x+15,1),(x+w-15,-1)]:
            for yy,dy in [(y+15,1),(y+h-15,-1)]:
                line(xx,yy,xx+dx*40,yy,INK,.8)
                line(xx,yy,xx,yy+dy*40,INK,.8)
                diamond(xx+dx*6,yy+dy*6,2)
    return x,w


def seal(x,y,label='ЯРМАРКА',r=30,angle=-12,color=RED):
    c.saveState();c.translate(x,y);c.rotate(angle)
    c.setStrokeColor(color);c.setLineWidth(1.3)
    c.circle(0,0,r); c.setLineWidth(.5);c.circle(0,0,r-3)
    for i in range(32):
        a=i*math.tau/32
        line(math.cos(a)*(r-6),math.sin(a)*(r-6),math.cos(a)*(r-8),math.sin(a)*(r-8),color,.5)
    text(label,0,-3,8,'Bold',color,maxw=r*1.65)
    diamond(0,12,4,color); diamond(0,-14,3,color)
    c.restoreState()


def moon(x,y,r=25):
    c.saveState();c.translate(x,y)
    p=c.beginPath();p.moveTo(0,r)
    p.curveTo(-r*1.4,r*.6,-r*1.4,-r*.7,0,-r)
    p.curveTo(-r*.55,-r*.55,-r*.55,r*.55,0,r)
    c.setFillColor(INK);c.drawPath(p,stroke=0,fill=1)
    for a,b in [(14,14),(24,-3),(7,-17)]:star(a,b,3)
    c.restoreState()


def crystal(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    path([(0,50),(23,18),(16,-25),(0,-50),(-18,-26),(-23,18)])
    path([(0,50),(8,10),(0,-50),(-9,9)])
    line(-23,18,-9,9);line(23,18,8,10);line(-18,-26,0,-50)
    for i in range(7):line(-19+i*1.5,15-i*7,-10+i*.5,10-i*5,width=.45)
    c.restoreState()


def crest(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    c.setStrokeColor(INK);c.setLineWidth(.6);c.circle(0,0,74)
    for i in range(64):
        a=math.tau*i/64
        line(math.cos(a)*78,math.sin(a)*78,math.cos(a)*(83 if i%4 else 88),math.sin(a)*(83 if i%4 else 88),width=.5)
    for sign in [-1,1]:
        c.saveState();c.scale(sign,1)
        path([(16,10),(45,44),(100,56),(79,19),(95,-6),(62,2),(62,-25),(35,-9),(18,-21)])
        for end in [(100,56),(79,19),(95,-6),(62,2),(62,-25)]:line(25,8,*end,width=.65)
        for i in range(9):line(43+i*5,38+i*1.4,35+i*4,22+i*.5,width=.4)
        c.restoreState()
    crystal(0,0,.95)
    c.restoreState()


def flask(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    p=c.beginPath();p.moveTo(-10,40);p.lineTo(10,40);p.lineTo(10,14)
    p.curveTo(56,-35,39,-49,0,-49);p.curveTo(-39,-49,-56,-35,-10,14);p.close()
    c.setLineWidth(1.5);c.setStrokeColor(INK);c.drawPath(p)
    c.rect(-13,40,26,7,fill=0,stroke=1)
    line(-30,-16,30,-16,width=.6)
    for i in range(8):line(-26+i*4,-39,-34+i*4,-22,width=.4)
    star(0,-23,10)
    for xx,yy in [(-3,23),(2,55),(-9,65)]:c.circle(xx,yy,2)
    c.restoreState()


def dice(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    for xx,yy,a in [(-24,8,-15),(26,-7,12)]:
        c.saveState();c.translate(xx,yy);c.rotate(a);c.setLineWidth(1.5)
        c.setStrokeColor(INK);c.roundRect(-23,-23,46,46,4)
        c.setFillColor(INK)
        for dx,dy in [(-12,-12),(12,-12),(0,0),(-12,12),(12,12)]:c.circle(dx,dy,2.7,fill=1,stroke=0)
        for j in range(5):line(-20+j*3,-20,-20+j*3,-15,width=.4)
        c.restoreState()
    c.restoreState()


def chest(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    path([(-85,-35),(49,-46),(89,-15),(89,38),(-48,51),(-85,19)])
    path([(-85,19),(49,7),(89,38)] ,close=False)
    line(49,7,49,-46);line(-48,51,-48,0)
    # Доски, железные полосы, заклёпки.
    for yy in [-23,-10,3]:line(-83,yy,47,yy-10,width=.65)
    for xx in [-64,28]:
        path([(xx,17),(xx+11,16),(xx+11,-43),(xx,-42)])
        for yy in [8,-10,-28]:c.circle(xx+5,yy,1.6,fill=1,stroke=0)
    path([(-17,10),(8,8),(8,-16),(-17,-14)],fill=HexColor('#E5D8BD'))
    c.circle(-4,-2,3,fill=1,stroke=0);line(-4,-2,-4,-8,width=2)
    for i in range(11):line(52+i*3,-39+i*2,52+i*3,-16+i*2,width=.4)
    # Из щели выглядывают два глаза.
    for xx in [-38,19]:
        p=c.beginPath();p.moveTo(xx-8,22);p.curveTo(xx,29,xx+7,28,xx+12,21)
        p.curveTo(xx+4,16,xx-3,17,xx-8,22);c.drawPath(p)
        c.circle(xx+2,22,2,fill=1,stroke=0)
    for xx in [-115,116]:star(xx,14,7)
    c.restoreState()


def shadow(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    # Сутулая тень в широкополой шляпе.
    pts=[(-33,66),(-17,72),(-7,97),(15,85),(23,68),(42,59),(13,56),(15,39),
         (4,31),(30,10),(46,-36),(34,-42),(13,-8),(17,-62),(8,-82),(19,-124),
         (36,-138),(9,-137),(-8,-89),(-19,-137),(-44,-140),(-33,-126),(-29,-79),
         (-35,-39),(-59,-69),(-66,-61),(-43,-17),(-21,22),(-10,34),(-16,52),(-39,57)]
    path(pts,INK,.8)
    for i in range(14):line(-22+i*2,-35,-11+i*1.6,13,HexColor('#8D816E'),.5)
    for i in range(9):line(-54+i*12,-145,-36+i*12,-145,FAINT,.6)
    c.restoreState()


def eye(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    p=c.beginPath();p.moveTo(-52,0);p.curveTo(-20,30,20,30,52,0);p.curveTo(20,-30,-20,-30,-52,0)
    c.setStrokeColor(INK);c.setLineWidth(1.3);c.drawPath(p)
    c.circle(0,0,18);c.setFillColor(INK);c.circle(0,0,7,fill=1,stroke=0)
    for i in range(16):
        a=i*math.tau/16
        line(math.cos(a)*10,math.sin(a)*10,math.cos(a)*16,math.sin(a)*16,width=.5)
    for i in range(7):
        a=math.pi*(i+1)/8
        line(math.cos(a)*49,math.sin(a)*30,math.cos(a)*64,math.sin(a)*42,width=.7)
    c.restoreState()


def mirror(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    c.setStrokeColor(INK);c.setLineWidth(1.2)
    c.ellipse(-32,-42,32,42);c.ellipse(-27,-37,27,37)
    for i in range(24):
        a=i*math.tau/24
        line(33*math.cos(a),43*math.sin(a),37*math.cos(a),47*math.sin(a),width=.7)
    path([(-6,-44),(6,-44),(9,-76),(-9,-76)])
    for i in range(3):line(-14+i*9,-15,3+i*9,14,width=.6)
    star(-3,17,9);c.restoreState()


def quill(x,y,s=1):
    c.saveState();c.translate(x,y);c.scale(s,s)
    path([(-30,-40),(-15,17),(13,49),(36,63),(30,26),(8,-7),(-30,-40)])
    line(-42,-57,31,55,width=1.5)
    for i in range(9):
        yy=-17+i*7;xx=-17+i*4
        line(xx,yy,xx-5,yy+20,width=.5);line(xx,yy,xx+15,yy+3,width=.5)
    c.restoreState()


def end(): c.showPage()


# 1. Большая афиша — орнаментальная ярмарочная печать.
paper(29,H-58,1,border='double')
text('СЛУШАЙТЕ, ДОБРЫЕ ЛЮДИ',W/2,758,13,'Bold',maxw=460)
rule(W/2,740,415,RED)
text('ЯРМАРКА',W/2,670,63,'Display',RED,maxw=470)
text('УКРАДЕННОЙ',W/2,618,42,'Display',maxw=470)
text('МАГИИ',W/2,556,68,'Display',maxw=470)
crest(W/2,413,1.12)
lines(['Покупайте то, чего вам недоставало.', 'Продавайте то, чего никто не хватится.'],W/2,280,20,29)
rule(W/2,227,360)
lines(['Прежде чем назвать цену,', 'убедитесь, что это не ваше имя.'],W/2,188,21,30,'Italic')
text('ТОРГ  •  РЕМЕСЛО  •  ДИКОВИНЫ',W/2,89,12,'Bold',RED,maxw=450)
end()

# 2. Поиск тени, с настоящими отрывными полосками.
paper(29,H-58,2,tone='#F4EAD4')
text('ПРОПАЖА!',W/2,751,56,'Display',maxw=470)
text('ПОТЕРЯНА ТЕНЬ',W/2,704,31,'Bold',maxw=470)
rule(W/2,682,415)
shadow(W/2,517,.91)
text('Особые приметы:',W/2,353,18,'Italic')
lines(['Длинная, сутулая,', 'вечером становится наглее.', 'На имя хозяина не отзывается.'],W/2,321,21,30)
c.saveState();c.translate(W/2,199);c.rotate(-3)
text('Не кормить обещаниями.',0,0,30,'Hand',RED,maxw=475);c.restoreState()
line(49,157,W-49,157,INK,.6)
labels=['Я её видел','Она за вами','Это моя','Я её видел','Она за вами','Это моя']
step=(W-98)/6
for i,label in enumerate(labels):
    xx=49+i*step
    if i:
        c.setDash(2,3);line(xx,34,xx,156,FAINT,.6);c.setDash()
    c.saveState();c.translate(xx+step/2+5,49);c.rotate(90)
    text(label,0,0,16,'Hand',align='left',maxw=102);c.restoreState()
end()

# 3. Две аккуратные вывески.
paper(435,378,3,tone='#F5EFDE',border='double')
text('МАСТЕРСКАЯ ЯРМАРКИ',W/2,773,12,'Bold',GREEN,maxw=450)
text('Изготовим по заказу',W/2,727,32,'Display',maxw=460)
flask(114,609,.80)
lines(['Очищающее зелье', 'Защитный талисман', 'Фокус силы', 'Камень облика'],333,670,21,31,'Serif',maxw=330)
rule(W/2,541,385,GREEN)
text('Приносите ингредиенты и золото.',W/2,511,18,'Bold',maxw=465)
text('Объяснять, зачем вам это понадобилось,',W/2,483,16,'Italic',maxw=465)
text('необязательно.',W/2,462,16,'Italic')
paper(29,378,4,tone='#EFEADB',border='corner')
text('СЕГОДНЯ В ТАВЕРНЕ',W/2,367,12,'Bold',RED)
text('КОСТИ',W/2,319,45,'Display',maxw=460)
text('НА ОДНУ МОНЕТУ',W/2,289,23,'Bold',maxw=460)
dice(W/2,231,.85)
lines(['Два игрока. По одной игровой монете.', 'У кого выпало больше — тот забирает банк.'],W/2,168,18,27,maxw=470)
rule(W/2,116,370)
lines(['Души, чужие вещи и осколки сердца', 'в качестве ставок не принимаются.'],W/2,89,15,22,'Italic')
end()

# 4. Частная покупка с перепиской и предложение услуг.
paper(435,378,5,tone='#F5ECD9')
moon(108,745,25)
text('КУПЛЮ',341,754,38,'Display',maxw=360)
text('ЛУННУЮ ПЫЛЬ',W/2,705,37,'Display',maxw=465)
rule(W/2,680,420)
lines(['Без примеси обычной.', 'Я уже обжигался.'],W/2,632,25,37,'Hand')
c.saveState();c.translate(131,522);c.rotate(4)
lines(['Ты её поджигал.', 'Конечно, обжигался.'],0,0,28,32,'Hand',RED,align='left',maxw=390)
c.restoreState()
line(103,548,84,580,RED,.9);line(84,580,82,569,RED,.9);line(84,580,94,575,RED,.9)
paper(29,378,6,tone='#F8F3E7',border='double')
text('ДЕЛИКАТНЫЕ УСЛУГИ',W/2,366,11,'Bold',GREEN)
text('Моральная',W/2,323,35,'Bold',maxw=460)
text('поддержка',W/2,284,35,'Bold',maxw=460)
rule(W/2,261,340,GREEN)
lines(['Постою рядом во время неприятного разговора.', 'Многозначительно кивну.', 'По предварительной договорённости ахну.'],W/2,227,17,29,maxw=470)
text('Искреннее участие',W/2,112,21,'Italic')
text('оплачивается отдельно.',W/2,84,21,'Italic')
end()

# 5. Большое объявление о розыске с гравюрой шкатулки.
paper(29,H-58,7,tone='#EEE3CB',border='corner')
text('ОБЪЯВЛЕНИЕ ДЛЯ ВСЕХ',W/2,756,13,'Bold',maxw=470)
text('РОЗЫСК',W/2,672,81,'Display',RED,maxw=475)
rule(W/2,646,450)
lines(['Разыскивается человек,', 'продавший мне'],W/2,593,23,32)
text('«совершенно безопасную»',W/2,506,27,'Italic',maxw=470)
line(91,496,506,500,RED,.9)
text('шкатулку.',W/2,465,30,'Bold')
chest(W/2,337,1.30)
rule(W/2,232,380)
lines(['Шкатулка', 'тоже его разыскивает.'],W/2,182,32,39,'Hand',RED)
seal(477,91,'РОЗЫСК',27,8)
end()

# 6. Закрытая лавка предсказателя и правила таверны.
paper(435,378,8,tone='#F3ECDC',border='corner')
eye(W/2,748,.75)
text('ПРЕДСКАЖУ',W/2,681,33,'Display',maxw=470)
text('ВАШЕ БУДУЩЕЕ',W/2,643,33,'Display',maxw=470)
line(111,655,488,675,RED,1.5)
line(110,646,490,663,RED,.7)
text('Приём временно прекращён.',W/2,585,21,'Serif',maxw=470)
c.saveState();c.translate(W/2,518);c.rotate(-4)
text('Увидел своё.',0,0,38,'Hand',RED,maxw=470);c.restoreState()
paper(29,378,9,tone='#EEF0E5',border='double')
text('ОТ ХОЗЯЕВ ТАВЕРНЫ',W/2,366,12,'Bold',GREEN)
text('Уважаемые посетители!',W/2,322,29,'Display',maxw=460)
mirror(112,216,.72)
lines(['Если ваше отражение осталось', 'за столом после вашего ухода,', 'вернитесь и заберите его.'],344,263,18,28,maxw=350)
rule(W/2,140,390,GREEN)
lines(['Оно снова заказывает', 'за ваш счёт.'],W/2,107,22,28,'Italic')
end()

# 7. Приглашение рассказать историю и свободный бланк.
paper(435,378,10,tone='#F8F1E3')
text('СОБИРАЮ',W/2,764,31,'Display',maxw=460)
text('НЕВЕРОЯТНЫЕ ИСТОРИИ',W/2,728,29,'Display',maxw=470)
quill(112,627,.72)
lines(['Расскажите, что вы потеряли', 'из-за магии.', 'Или что благодаря ей нашли.'],344,666,19,30,maxw=350)
rule(W/2,551,400)
lines(['Имена можно выдумать.', 'Историю — постарайтесь нет.'],W/2,512,26,34,'Hand')
paper(29,378,11,tone='#F6EFDF',border='corner')
text('ТРЕБУЕТСЯ',W/2,353,39,'Display',maxw=460)
line(70,325,W-70,325,INK,.7)
for title, yy in [('Принести / сделать:',292),('Награда:',217),('Найти заказчика:',166),('Успеть до:',115)]:
    text(title,71,yy,16,'Italic',align='left')
    line(71,yy-23,W-71,yy-23,FAINT,.6)
line(71,246,W-71,246,FAINT,.6)
text('ЗАКАЗЫ • ОБМЕНЫ • ПОРУЧЕНИЯ',W/2,54,10,'Bold',GREEN)
end()
c.save()
print(OUT)
