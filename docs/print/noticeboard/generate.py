"""Семь листов A4 с состаренными рукописными объявлениями.

Запуск: uv run --with reportlab==5.1.0 python docs/print/noticeboard/generate.py
Изображения не меняются: фрагменты атласа выбираются в PDF областями отсечения.
"""
from pathlib import Path
import random
import re
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).parent
ASSETS = HERE / 'assets'
OUT = ROOT / 'output/pdf/magic-fair-noticeboard-v1.pdf'
for name, file in {
    'Marck': 'MarckScript-Regular.ttf', 'Bad': 'BadScript-Regular.ttf',
    'Caveat': 'Caveat-Medium.ttf', 'Neucha': 'Neucha.ttf',
    'Underdog': 'Underdog-Regular.ttf',
}.items():
    pdfmetrics.registerFont(TTFont(name, str(HERE / 'fonts' / file)))

INK = HexColor('#34251C')
RED = HexColor('#6F3024')
LIGHT = HexColor('#66513D')
W, H = A4
OUT.parent.mkdir(parents=True, exist_ok=True)
c = canvas.Canvas(str(OUT), pagesize=A4, pageCompression=1)
c.setTitle('Ярмарка украденной магии — старые рукописные объявления')
c.setAuthor('Andrew Piskunov')
c.setSubject('Десять объявлений и бланк заказа. Семь листов A4. Рукописная редакция.')
rng = random.Random(311026)
written = []


def paper(y, h, variant=0):
    name = 'parchment-portrait.png' if h > 500 else 'parchment-landscape.png'
    c.saveState()
    x, width = 25, W-50
    if variant % 2:
        c.translate(x+width, y+h); c.rotate(180)
        c.drawImage(str(ASSETS/name), 0, 0, width, h)
    else:
        c.drawImage(str(ASSETS/name), x, y, width, h)
    c.restoreState()


def hand(s, x, y, size=24, font='Marck', color=INK, angle=0, align='center', maxw=460):
    """Неровная строка: небольшие различия наклона, нажима и положения слов."""
    width = pdfmetrics.stringWidth(s, font, size)
    assert width <= maxw, (s, size, width, maxw)
    written.append(s)
    c.saveState(); c.translate(x,y); c.rotate(angle)
    pos = -width/2 if align == 'center' else (-width if align == 'right' else 0)
    c.setFillColor(color)
    for token in re.findall(r'\S+\s*',s):
        c.saveState(); c.translate(pos, rng.uniform(-.38,.38))
        c.rotate(rng.uniform(-.35,.35)); c.setFillAlpha(rng.uniform(.85,.99))
        c.setFont(font,size+rng.uniform(-.12,.12)); c.drawString(0,0,token)
        c.restoreState()
        pos += pdfmetrics.stringWidth(token,font,size)
    c.restoreState()


def lines(ss,x,y,size=24,leading=31,font='Marck',color=INK,angle=0,align='center',maxw=460):
    for i,s in enumerate(ss):
        hand(s,x+rng.uniform(-1.6,1.6),y-i*leading,size,font,color,
             angle+rng.uniform(-.45,.45),align,maxw)


def stroke(x1,y1,x2,y2,color=INK,width=.8):
    c.setStrokeColor(color); c.setLineWidth(width)
    p=c.beginPath();p.moveTo(x1,y1);dx=x2-x1;dy=y2-y1
    p.curveTo(x1+dx*.3,y1+dy*.3+rng.uniform(-1.2,1.2),
              x1+dx*.7,y1+dy*.7+rng.uniform(-1.2,1.2),x2,y2)
    c.drawPath(p)


# Координаты рисунков в исходном прозрачном атласе, ось y направлена вниз.
# Область отсечения отделяет соседние рисунки, не изменяя исходное PNG.
ART_BOXES = {
    'dragon': (97,137,434,440), 'shadow': (586,64,787,425),
    'alchemy': (948,129,1267,444), 'dice': (93,540,401,817),
    'dust': (548,514,801,795), 'support': (898,524,1285,812),
    'chest': (57,894,413,1151), 'eye': (523,867,824,1136),
    'mirror': (1012,852,1177,1162),
}
ART = {name: [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
       for name,(x0,y0,x1,y1) in ART_BOXES.items()}


def art(name,cx,cy,width,height,angle=0):
    pts=ART[name]
    x0=min(p[0] for p in pts);x1=max(p[0] for p in pts)
    y0=min(p[1] for p in pts);y1=max(p[1] for p in pts)
    scale=min(width/(x1-x0),height/(y1-y0))
    ox=cx-(x1-x0)*scale/2;oy=cy-(y1-y0)*scale/2
    c.saveState();c.translate(cx,cy);c.rotate(angle);c.translate(-cx,-cy)
    p=c.beginPath()
    for i,(xx,yy) in enumerate(pts):
        coord=(ox+(xx-x0)*scale,oy+(y1-yy)*scale)
        if i==0:p.moveTo(*coord)
        else:p.lineTo(*coord)
    p.close();c.clipPath(p,stroke=0,fill=0)
    c.setBlendMode('Multiply');c.setFillAlpha(.93)
    c.drawImage(str(ASSETS/'simple-ink-atlas.png'),ox-x0*scale,
                oy-(1199-y1)*scale,1312*scale,1199*scale,mask='auto')
    c.restoreState()


def flourish(x,y,w=180,color=INK):
    stroke(x-w/2,y,x+w/2,y+2,color,.7)
    stroke(x-w/2+16,y-4,x+w/2-30,y-2,color,.4)


def end():c.showPage()


# 1. Размашистое приглашение на ярмарку.
paper(25,H-50)
hand('Слушайте, добрые люди!',W/2,754,25,'Bad',angle=-1.1)
hand('Ярмарка',W/2,682,72,'Marck',color=RED,angle=.7)
hand('украденной магии',W/2,622,45,'Marck',angle=-.6)
flourish(W/2,602,265)
art('dragon',W/2,426,260,270,angle=-2)
lines(['Покупайте то, чего вам недоставало.',
       'Продавайте то, чего никто не хватится.'],W/2,259,26,35,'Caveat',angle=-.4)
lines(['Прежде чем назвать цену,', 'убедитесь, что это не ваше имя.'],W/2,159,29,38,'Marck',angle=1.2)
end()

# 2. Лист о пропаже тени с отрывными записками.
paper(25,H-50,1)
hand('Пропажа!',W/2,720,54,'Bad',angle=-1.2)
hand('Потеряна тень',W/2,659,41,'Marck',angle=.8)
art('shadow',W/2,496,232,260,angle=-2)
hand('Особые приметы:',W/2,341,24,'Bad',angle=-.8)
lines(['Длинная, сутулая,', 'вечером становится наглее.',
       'На имя хозяина не отзывается.'],W/2,309,27,30,'Caveat',angle=-1)
hand('Не кормить обещаниями.',W/2,193,30,'Marck',RED,angle=1)
stroke(57,158,W-57,160,LIGHT,.6)
labels=['Я её видел','Она за вами','Это моя','Я её видел','Она за вами','Это моя']
step=(W-114)/6
for i,label in enumerate(labels):
    xx=57+i*step
    if i:
        c.setDash(2,5);stroke(xx,40,xx,157,LIGHT,.5);c.setDash()
    c.saveState();c.translate(xx+step/2+5,54);c.rotate(90)
    hand(label,0,0,16.5,'Marck',align='left',maxw=96);c.restoreState()
end()

# 3. Объявление мастера и приглашение за игральный стол.
paper(436,378)
hand('Изготовим по заказу',W/2,746,40,'Marck',angle=-1.2)
art('alchemy',132,626,132,150,angle=2)
lines(['Очищающее зелье', 'Защитный талисман', 'Фокус силы', 'Камень облика'],
      362,686,26,32,'Caveat',angle=-.6,maxw=280)
hand('Приносите ингредиенты и золото.',W/2,533,25,'Marck',angle=.5)
lines(['Объяснять, зачем вам это понадобилось,', 'необязательно.'],
      W/2,502,23,27,'Caveat',angle=-1)
paper(25,384,1)
hand('Кости на одну монету',W/2,348,36,'Bad',angle=1,maxw=460)
art('dice',W/2,249,135,113,angle=4)
lines(['Два игрока. По одной игровой монете.',
       'У кого выпало больше — тот забирает банк.'],W/2,171,25,30,'Caveat',angle=-.5)
lines(['Души, чужие вещи и осколки сердца', 'в качестве ставок не принимаются.'],
      W/2,101,23,27,'Marck',angle=1)
end()

# 4. Записка покупателя и рукописная реклама поддержки.
paper(436,378,1)
hand('Куплю лунную пыль',W/2,748,39,'Caveat',angle=1.4)
art('dust',129,617,117,139,angle=-6)
lines(['Без примеси обычной.', 'Я уже обжигался.'],356,665,28,39,'Bad',angle=-1,maxw=290)
lines(['Ты её поджигал.', 'Конечно, обжигался.'],347,545,29,33,'Marck',RED,angle=3,maxw=300)
stroke(244,570,231,594,RED,.8);stroke(231,594,230,582,RED,.8)
paper(25,384)
lines(['Окажу моральную', 'поддержку'],W/2,352,36,38,'Marck',angle=-1.2)
art('support',132,218,133,123,angle=-2)
lines(['Постою рядом во время', 'неприятного разговора.', 'Многозначительно кивну.',
       'По предварительной', 'договорённости ахну.'],355,270,23,28,'Caveat',angle=.5,maxw=300)
hand('Искреннее участие оплачивается отдельно.',W/2,85,24,'Marck',angle=-1.4,maxw=470)
end()

# 5. Розыск. Заголовок, подпись и рисунок будто сделаны разными руками.
paper(25,H-50)
hand('Розыск',W/2,707,91,'Marck',RED,angle=-2)
flourish(W/2,681,323,RED)
lines(['Разыскивается человек, продавший мне', '«совершенно безопасную» шкатулку.'],
      W/2,613,29,42,'Bad',angle=.3,maxw=465)
stroke(95,567,495,575,RED,.8)
art('chest',W/2,389,360,275,angle=-2)
lines(['Шкатулка', 'тоже его разыскивает.'],W/2,191,37,46,'Marck',RED,angle=1.8)
end()

# 6. Закрытая лавка предсказателя; записка хозяев таверны.
paper(436,378)
art('eye',W/2,732,93,96,angle=3)
hand('Предскажу ваше будущее',W/2,635,35,'Marck',angle=-1)
stroke(104,648,493,657,RED,1);stroke(112,641,481,650,RED,.55)
hand('Приём временно прекращён.',W/2,573,28,'Caveat',angle=.5)
hand('Увидел своё.',W/2,502,39,'Bad',RED,angle=2.5)
paper(25,384,1)
hand('Уважаемые посетители!',W/2,347,34,'Marck',angle=.7)
art('mirror',130,230,125,140,angle=-8)
lines(['Если ваше отражение осталось', 'за столом после вашего ухода,',
       'вернитесь и заберите его.'],355,278,23,32,'Caveat',angle=-.8,maxw=316)
lines(['Оно снова заказывает', 'за ваш счёт.'],W/2,128,29,34,'Marck',angle=1.3)
end()

# 7. Личная записка собирателя историй и свободный бланк.
paper(436,378,1)
lines(['Собираю невероятные', 'истории'],W/2,744,38,42,'Bad',angle=-1.2)
lines(['Расскажите, что вы потеряли из-за магии.', 'Или что благодаря ей нашли.'],
      W/2,628,26,37,'Caveat',angle=.6,maxw=465)
lines(['Имена можно выдумать.', 'Историю — постарайтесь нет.'],
      W/2,533,29,35,'Marck',angle=-1.5)
paper(25,384)
hand('Требуется',W/2,351,45,'Marck',angle=.7)
stroke(77,321,W-77,323,INK,.6)
for title,yy in [('Принести / сделать:',288),('Награда:',212),('Найти заказчика:',158),('Успеть до:',103)]:
    hand(title,78,yy,23,'Caveat',align='left',angle=-.5)
    stroke(77,yy-22,W-77,yy-20,LIGHT,.5)
stroke(77,242,W-77,243,LIGHT,.5)
end()
c.save()
print(f'{OUT}\nСтраниц: 7. Рукописных строк: {len(written)}.')
