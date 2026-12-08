NICK='@alyonatsymmer'; N=10
css=open('style.css').read()
o=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
top=lambda n:f'<div class="nick">{NICK}</div><div class="num">{n:02d} / {N:02d}</div>'
foot='<div class="foot5"><span>чек-ап реклами</span><span>гортай →</span></div>'
def sec(n,cls,body,img=None):
    st=f' style="background-image:url(img/{img})"' if img else ''
    o.append(f'<section class="slide {cls}" id="s{n}"{st}>{top(n)}{body}</section>')
sec(1,'photo','''<div class="panel"><span class="pill">чек-ап реклами</span><h1>Куди зникають клієнти з реклами?</h1><div class="line"></div>
<div class="lead">4 точки, які варто перевірити, перш ніж міняти таргет</div></div>''','cover.jpg')
bars=[('1000','людей побачили рекламу','',100),('15','перейшли в профіль','−985',88),('4','написали','−11',76),('2','записались','−2',64),('1','прийшла','−1',52)]
bh=''.join(f'<div class="bar{" last" if i==4 else ""}" style="width:{w}%;align-self:center"><span><b>{a}</b>{t}</span>{f"<span class=drop>{d}</span>" if d else ""}</div>' for i,(a,t,d,w) in enumerate(bars))
sec(2,'blue',f'''<div class="body"><span class="pill">як це виглядає</span><h2 class="w">Із 1000 людей до тебе доходить одна</h2>
<div class="bars">{bh}</div><div class="small">* цифри умовні, для прикладу</div></div>{foot}''')
P=[('Бачать, але гортають','мало кліків, клік дорожчає',['Перша секунда креативу чіпляє?','Одразу зрозуміло, що за послуга і для кого?','Креатив не крутиться без змін місяцями?'],'Зроби 3 креативи з різним першим кадром'),
   ('Заходять, але мовчать','переходи є, а повідомлень немає',['Шапка відповідає: що, для кого і де?','В актуальному є ціни, роботи, відгуки?','Зрозуміло, куди і що написати?'],'Закріпи пост із цінами, роботами і відгуками'),
   ('Пишуть, але не купують','діалогів багато, записів мало',['Як швидко ви відповідаєте?','Пояснюєте цінність, а не лише називаєте ціну?','Пропонуєте конкретний день і час?'],'Шаблони відповідей і відповідь до 15 хвилин'),
   ('Записуються, але не доходять','записів більше, ніж візитів',['Нагадуєте напередодні?','Запис не на дату «через місяць»?','Є передоплата або підтвердження?'],'Нагадування за добу + підтвердження візиту')]
STG=['етап: реклама','етап: профіль','етап: переписка','етап: візит']
for k,(t,s,ch,f) in enumerate(P):
    li=''.join(f'<li><span class="box"></span>{c}</li>' for c in ch)
    sec(k+3,'light',f'''<div class="body"><div class="pt"><div class="bignum">{k+1:02d}</div><span class="pill">{STG[k]}</span></div><h2>{t}</h2>
<div class="sym"><span>симптом</span>{s}</div><div class="h5">перевір себе</div><ul class="cl">{li}</ul>
<div class="fix"><span>що зробити</span>{f}</div></div>{foot}''')
sec(7,'photo','''<div class="panel" style="padding:44px 56px 50px"><span class="pill">важливо</span><h1 class="fin" style="font-size:70px;margin-top:28px">Реклама приводить людей. Клієнтами їх робиш ти</h1><div class="line"></div><div class="lead" style="font-size:34px">Тому перевіряти треба весь шлях, а не лише рекламний кабінет</div></div>''','arch.jpg')
sec(8,'blue',f'''<div class="body"><span class="pill">чесно про таргет</span><h2 class="w">Хто за що відповідає</h2>
<div class="cols"><div class="cbox a"><h4>таргетолог</h4><ul><li>Кому показати</li><li>Що показати</li><li>Скільки коштує клік</li><li>Тести й аналітика</li></ul></div>
<div class="cbox b"><h4>твій бізнес</h4><ul><li>Профіль і ціни</li><li>Швидкість відповіді</li><li>Продаж у Direct</li><li>Сервіс і повторні візити</li></ul></div></div>
<div class="cta">Якщо клієнти губляться після кліку — новий креатив чи аудиторія цього не виправлять</div></div>{foot}''')
S=['Відкрий Ads Manager за останні 7–14 днів','Подивись CTR і ціну за клік','Порівняй кліки з кількістю нових діалогів','Порахуй, скільки діалогів стали записами']
sl=''.join(f'<li><em>{i+1}</em>{s}</li>' for i,s in enumerate(S))+'<li class="end"><em>✓</em>Де найбільший обвал — з того і починай</li>'
sec(9,'light',f'''<div class="body"><span class="pill">збережи</span><h2 style="margin-top:30px">Чек-ап за 10 хвилин</h2><ol class="steps">{sl}</ol></div>{foot}''')
sec(10,'photo','''<div class="panel"><span class="pill">давай розберемо</span><h1 class="fin">Не знаєш, де губляться твої клієнти?</h1><div class="line"></div>
<div class="lead">Пиши в Direct — подивимось твою рекламу разом</div></div>''','final.jpg')
o.append('</body></html>')
open('carousel.html','w').write('\n'.join(o))
