"""Новые иллюстрированные декорации. Вызывается из generate.py после листа 40."""
from PIL import Image
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm


def append_illustrations(g):
    c=g['c']; text=g['text']; lines=g['lines']; paper=g['paper']
    stroke=g['stroke']; end=g['end']; region=g['image_region']
    ink=g['INK']; red=g['RED']; faint=g['FAINT']
    folder=g['ASSETS']/'illustrations-v2'
    specs={
        'bestiary':(3,1,['paw','wing','eye']),
        'portraits':(2,1,['peddler','woman']),
        'signs':(3,1,['mug','mortar','coin']),
        'catalogue':(3,1,['key','mirror','cage']),
        'tracks':(2,2,['print','scratches','scale','chip']),
        'covers':(3,1,['ash','toad','healer']),
        'letters':(2,2,['house','twig','face','hands']),
        'outpost':(1,1,['outpost']), 'sky':(1,1,['sky']),
        'tavern':(1,1,['fisherman']), 'footprint':(1,1,['footprint'])}
    boxes={}
    for file,(cols,rows,names) in specs.items():
        path=folder/(file+'.png')
        with Image.open(path) as im:
            iw,ih=im.size
            for i,name in enumerate(names):
                box=(int(i%cols*iw/cols),int(i//cols*ih/rows),
                     int((i%cols+1)*iw/cols),int((i//cols+1)*ih/rows))
                # Делители учитывают реальные интервалы между рисунками.
                if file=='bestiary':
                    edges=[0,.32,.69,1];box=(int(edges[i]*iw),0,int(edges[i+1]*iw),ih)
                if file=='letters':
                    split=.57 if i<2 else .50
                    box=(0 if i%2==0 else int(split*iw),int(i//2*ih/2),
                         int(split*iw) if i%2==0 else iw,int((i//2+1)*ih/2))
                if file=='tracks' and i>=2:
                    box=(box[0],575,box[2],ih)
                boxes[(file,name)]=box

    def art(file,name,x,y,w,h):
        if file=='tracks' and name=='print':file=name='footprint'
        region(folder/(file+'.png'),boxes[(file,name)],x-w/2,y-h/2,w,h,True,True)

    # 41. След и глаз, с разными почерками наблюдателя и читателя.
    paper(13,14,184,269,0)
    text('О крылатых тварях',105,261,34,'Bad',angle=-.5,maxw=170)
    text('Из дорожной тетради',109,247,19,'Caveat',maxw=165)
    art('bestiary','paw',65,185,75,92)
    lines(['Три когтя.', 'Средний длиннее.', 'Край следа уходит', 'глубоко в глину.'],
          147,215,23,13,'Caveat',maxw=83)
    text('Лапу не видел. Судил по следу.',108,132,22,'Marck',red,angle=1,maxw=166)
    art('bestiary','eye',65,87,76,65)
    lines(['Зрачок узкий.', 'Так описал возчик.', 'За точность', 'не ручаюсь.'],147,110,23,13,'Caveat',maxw=80)
    text('Переписано с чужого листа.',107,31,20,'Marck',maxw=160)
    end('Бестиарий: лапа и глаз')

    # 42. Один крупный рисунок вместо плотного разворота энциклопедии.
    paper(15,16,180,265,3)
    text('О строении крыла',105,253,34,'Marck',angle=.8,maxw=165)
    art('bestiary','wing',105,171,158,123)
    lines(['Перепонка натянута между костями.', 'У края тоньше, у сгиба темнее.',
           'В полёте всё выглядит иначе.'],105,88,26,16,'Caveat',maxw=160)
    text('Рисунок закончить при случае.',105,32,21,'Bad',red,angle=-1,maxw=164)
    end('Бестиарий: драконье крыло')

    # 43. Историческая зарисовка без новых фактов об обряде.
    paper(12,25,186,246,0)
    text('Застава у брода',105,242,35,'Bad',angle=-.8,maxw=167)
    text('Такою её помнили старики',105,224,21,'Marck',maxw=164)
    art('outpost','outpost',105,157,170,118)
    lines(['Когда над воротами ещё была крыша,', 'а через воду ходили по камням.'],
          105,74,24,14,'Caveat',maxw=165)
    text('Срисовано со старого листа.',110,42,20,'Marck',angle=1,maxw=160)
    end('Старая застава до разрушения')

    # 44. Два самостоятельных листка; лица не относятся к игровым ролям.
    for idx,(face,heading,ss,aside) in enumerate([
        ('peddler','Кто видел торговца?', ['Продал ключ. Замка не показал.', 'Хочу задать один вопрос.'], 'Нос другой, но точно он.'),
        ('woman','Ищу эту мастерицу', ['Оставила у меня свёрток.', 'Пусть заглянет к вечеру.'], 'Улыбку запомнил лучше лица.')]):
        yy=155-idx*141;paper(14,yy,182,126,idx*2)
        text(heading,105,yy+105,29,'Marck',maxw=166)
        art('portraits',face,54,yy+57,63,72)
        lines(ss,140,yy+70,19,13,'Caveat',maxw=91)
        text(aside,108,yy+13,20,'Bad',red,angle=-.7,maxw=165)
    end('Два портрета со слов очевидцев')

    # 45–47. Крупные изображения читаются через комнату.
    for i,(name,title,sub) in enumerate([
        ('mug',['Таверна','у брода'],'Заходи, путник.'),
        ('mortar',['Мастерская'],'Сломанное покажите мастеру.'),
        ('coin',['Торговые ряды'],'Сначала посмотри. Потом торгуйся.')]):
        paper(16,18,178,261,[2,0,3][i])
        lines(title,105,246,42,24,'Marck',maxw=162)
        art('signs',name,105,143,133,117)
        text(sub,105,48,23,'Caveat',angle=-.7,maxw=164)
        if i==0:text('Еда и питьё игровой силы не имеют.',105,31,16,'Caveat',maxw=164)
        end('Рисованная вывеска: '+['таверна','мастерская','торговые ряды'][i])

    # 48. Каталог служит декорацией: без выдачи вещей или обещания эффектов.
    paper(12,15,186,267,0)
    text('Диковины из дорожного сундука',105,260,27,'Bad',maxw=169)
    entries=[('key','Ключ без бородки',['Замок к нему ещё ищется.'],'3 золотых'),
             ('mirror','Зеркало в тряпке',['Тряпка входит в цену.'],'5 золотых'),
             ('cage','Пустая клетка',['Птица ушла своим ходом.'],'2 золотых')]
    for i,(name,title,ss,price) in enumerate(entries):
        yy=201-i*70
        art('catalogue',name,52,yy,58,65)
        text(title,135,yy+19,23,'Marck',maxw=105)
        lines(ss,135,yy+3,18,10,'Caveat',maxw=105)
        text(price,137,yy-15,20,'Bad',red,maxw=100)
        if i==0:
            stroke(120,yy-13,157,yy-15,red,.6)
            text('договоримся',144,yy-28,18,'Caveat',red,angle=2,maxw=92)
    text('Наличие спросить у хозяина сундука.',105,22,21,'Marck',angle=.6,maxw=167)
    end('Рисованный каталог диковин')

    # 49. Чистый фон: шаблоны можно перенести на нужный материал.
    text('Следы у переправы',105,276,27,'Marck',maxw=180)
    for name,x,y,w,h in [('print',61,205,87,104),('scratches',153,205,78,103),
                         ('scale',61,86,75,90),('chip',153,86,70,85)]:
        art('tracks',name,x,y,w,h)
    text('Шаблоны: перенести на тёмную бумагу и вырезать по внешнему контуру.',105,19,9,'Plain',color=faint,maxw=188)
    end('Следы, царапины и две чешуйки: шаблоны')

    # 50. Фантазийные созвездия, не астрономическая карта.
    paper(13,15,184,267,1)
    text('Небо над переправой',105,258,31,'Bad',maxw=164)
    art('sky','sky',105,162,169,169)
    text('Чаша',57,199,17,'Caveat',angle=-4,maxw=45)
    text('Птица',150,163,17,'Caveat',angle=7,maxw=45)
    text('Рыба',87,114,17,'Caveat',angle=-3,maxw=45)
    lines(['Луна была тонка. Ветер шёл с реки.', 'Последнюю звезду дорисовал по памяти.'],
          105,58,22,13,'Marck',maxw=166)
    end('Звёздная карта наблюдателя')

    # 51. Таверная картинка.
    paper(13,30,184,237,0)
    text('Богатый улов',105,240,39,'Marck',angle=-1,maxw=164)
    art('tavern','fisherman',105,158,170,140)
    lines(['Рыба ушла.', 'Сапог остался к ужину.'],105,70,28,17,'Bad',maxw=164)
    end('Таверная сценка: рыбак и сапог')

    # 52–54. Разворот 276 × 190 мм: две крышки по 130 мм, корешок 16 мм.
    cover_data=[('ash',['О свойствах','пепла'],'О свойствах пепла','С заметками на полях',2),
                ('toad',['Твари','у переправ'],'Твари у переправ','Рисунки с чужих слов',3),
                ('healer',['Записки','безымянного','лекаря'],'Записки лекаря','Тетрадь дорожная',0)]
    for name,title,spine,sub,kind in cover_data:
        c.setPageSize(landscape(A4))
        paper(10.5,10,276,190,kind)
        # Спокойная задняя крышка, нарисованная передняя справа.
        for x in [140.5,156.5]:
            stroke(x,10,x,200,faint,.3)
            stroke(x,6.5,x,9,faint,.5);stroke(x,201,x,203.5,faint,.5)
        lines(title,221.5,173,31,17,'Bad',maxw=115)
        art('covers',name,221.5,91,100,72)
        text(sub,221.5,32,19,'Caveat',maxw=116)
        c.saveState();c.translate(148.5*mm,105*mm);c.rotate(90)
        text(spine,0,-1.8,16,'Marck',maxw=167);c.restoreState()
        art('covers',name,75.5,104,37,34)
        text('Из дорожного собрания',75.5,36,17,'Marck',maxw=112)
        text('Обложка 130 × 190 мм · корешок 16 мм · сгибы по двум вертикальным линиям',148.5,4,8,'Plain',color=faint,maxw=280)
        end('Обложка книги: '+spine)

    # 55–56. Четыре вкладыша 110 × 78 мм для конвертов 120 × 85 мм.
    for k in range(2):
        for j,name in enumerate(['house','twig','face','hands'][k*2:k*2+2]):
            yy=175-j*120
            paper(50,yy,110,78,[0,3,0,1][k*2+j])
            art('letters',name,105,yy+42,88,55)
            caption={'house':'Помнишь эту калитку?', 'twig':'С той самой дороги.',
                     'face':'Рисовал по памяти.', 'hands':'Сбереги до встречи.'}[name]
            text(caption,105,yy+7,16,'Marck',angle=-.5,maxw=99)
        lines(['Два вкладыша 110 × 78 мм. Вырезать по контуру.',
               'Личное письмо можно написать на обороте.'],105,25,9,5,'Plain',color=faint,maxw=180)
        end('Рисунки для личных писем: '+str(k+1))
