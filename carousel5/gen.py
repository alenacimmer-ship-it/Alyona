NICK='@alyonatsymmer'; N=10; SER='аналітика'
css=open('style.css').read()
o=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&family=Roboto:wght@400;500;700&family=Caveat:wght@700&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
top=lambda n:f'<div class="top"><span>(01) {NICK}</span><span>{SER} · <span class="n">{n}/{N}</span></span></div>'
win=lambda body:f'<div class="win"><div class="dots"><span><i></i><i></i><i></i></span><b>×</b></div>{body}</div>'
def sec(n,cls,body,style=''):
    o.append(f'<section class="slide {cls}" id="s{n}"{style}>{top(n)}{body}</section>')
# 1 cover
sec(1,'photo cover',f'''<div class="cv"><span class="tag l">серія 01 · аналітика реклами</span><br><span class="hand" style="margin-top:26px">перевір свою рекламу</span>
<h1>Реклама<br>«не працює»?</h1><span class="big">Знайдемо, де злам</span></div><div class="scroll">гортай →</div>''',' style="background-image:url(img/cover.jpg)"')
# 2 path
steps=['Побачила рекламу в стрічці','Перейшла в профіль','Написала в Direct','Записалась на процедуру']
fl=''.join(f'<div class="st" style="width:{640-i*50}px">{s}</div><div class="ar"></div>' for i,s in enumerate(steps))+'<div class="st d" style="width:440px">Прийшла й оплатила</div>'
sec(2,'grid',f'''<div class="inner"><h2>Реклама — це<br>не одна кнопка</h2><div class="sub">це шлях клієнтки від показу до оплати</div>
{win('<div class="flow">'+fl+'</div><span class="note">приклад: салон краси</span>')}</div>''')
# 3 numbers
rows=[('10 000','показів реклами',''),('150','перейшли в профіль','CTR 1,5%'),('30','написали в Direct','20%'),('10','записались','33%'),('7','прийшли','70%')]
nb=''
for i,(a,b,m) in enumerate(rows):
    nb+=f'<div class="nr"><div class="nb"><b>{a}</b>{b}</div>'+(f'<span class="mt">{m}</span>' if m else '<span></span>')+'</div>'
    if i<len(rows)-1: nb+='<div class="gap"></div>'
sec(3,'photo',f'''<div class="inner"><h2>А тепер —<br>у цифрах</h2><div class="sub">на кожному кроці є своя метрика</div>
{win(nb+'<div class="foot">* цифри умовні · праворуч — скільки дійшли до наступного кроку</div>')}</div>''',' style="background-image:url(img/blur1.jpg)"')
# 4-7 breaks
B=[('sky','Показали,<br>але не клікнули','Показ реклами','Перехід у профіль','CTR нижче 1%, дорогий клік',
    ['Креатив зливається зі стрічкою — його гортають','У перші 3 секунди незрозуміло, що пропонуєш','Реклама летить не тим людям або не в тих місцях']),
   ('photo b2','Перейшли,<br>але не написали','Перехід у профіль','Повідомлення','переходів багато, діалогів одиниці',
    ['Реклама обіцяє одне, а в профілі зовсім інше','Немає цін, робіт і відгуків в актуальному','Незрозуміло, куди писати і що саме']),
   ('grid','Написали,<br>але не записались','Повідомлення','Запис','діалоги є, записів майже немає',
    ['Відповідь через пів дня — вона вже в іншого майстра','На «скільки коштує» — лише сухе число','Немає наступного кроку: «є вільна п’ятниця?»']),
   ('sky','Записались,<br>але не прийшли','Запис','Візит і оплата','багато записів, мало візитів',
    ['Ніхто не нагадав за день до запису','Запис на дату через 2–3 тижні — плани змінились','Немає передоплати чи підтвердження'])]
for k,(cls,t,a,b,sg,rs) in enumerate(B):
    n=k+4
    li=''.join(f'<li><em>{i+1:03d}</em>{r}</li>' for i,r in enumerate(rs))
    w=f'''<div class="leak"><div class="st">{a}</div><div class="h"></div><div class="st d">гортають далі</div></div>
<div class="down"><div class="v"><span>доходять одиниці</span></div><div class="ghost">{b}</div></div>
<div class="sign"><b>ознака:</b>{sg}</div><div class="why hand">чому так:</div><ul class="rs">{li}</ul>'''
    tg='tag l' if 'photo' in cls else 'tag'
    st=' style="background-image:url(img/blur2.jpg)"' if 'photo' in cls else ''
    sec(n,cls,f'<div class="inner"><span class="{tg}">злам {k+1:02d}</span><h2>{t}</h2>{win(w)}</div>',st)
# 8 who is responsible
col=lambda h,items,d:f'<div class="col"><h4>{h}</h4><div class="flow">'+'<div class="ar"></div>'.join(f'<div class="st{" d" if d else ""}" style="width:100%">{x}</div>' for x in items)+'</div></div>'
sec(8,'photo',f'''<div class="inner"><h2>Таргет — тільки<br>перший крок</h2><div class="sub">далі клієнтку «доводить» твій профіль і сервіс</div>
{win('<div class="two">'+col('реклама',['Показ','Клік','Перехід'],True)+col('твій бізнес',['Профіль','Переписка','Запис і візит'],False)+'</div><div class="sign" style="margin-top:34px"><b>висновок:</b>якщо злам після кліку — новий креатив не врятує</div>')}</div>''',' style="background-image:url(img/blur1.jpg)"')
# 9 fixes
F=[('01 · Не клікають','Новий креатив + тест офферів'),('02 · Не пишуть','Шапка, актуальне, ціни, кейси'),('03 · Не записуються','Відповідь до 15 хв + готові скрипти'),('04 · Не приходять','Нагадування за добу + передоплата')]
fx=''.join(f'<div class="fx"><div class="st">{a}</div><div class="h" style="height:3px;background:var(--dark)"></div><div class="st d">{b}</div></div>' for a,b in F)
sec(9,'sky',f'''<div class="inner"><h2>Кожен злам<br>можна полагодити</h2><div class="sub">збережи — і перевір свою рекламу за цією схемою</div>
{win(fx+'<div class="hand" style="font-size:46px;color:var(--dark);margin-top:10px">підпишись, щоб не пропустити наступну серію</div>')}</div>''')
# 10 final
sec(10,'photo',f'''<div class="fin"><span class="hand">а тепер чесно…</span><h3>Де твоя реклама ламається найчастіше?</h3>
<p>Напиши номер у коментарях — підкажу, з чого почати</p><div class="opts"><span>01</span><span>02</span><span>03</span><span>04</span></div></div>
<div class="save">збережи, щоб не загубити серію</div>''',' style="background-image:url(img/final.jpg)"')
o.append('</body></html>')
open('carousel.html','w').write('\n'.join(o))
