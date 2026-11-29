NICK='@alyonatsymmer'
S=[ # title, example, narrow, why
 ('Продукт тільки для когось','Барбершоп, товари для вагітних, дитячий садок','Стать або вік','Показувати рекламу тим, кому продукт фізично не потрібен, — це витрачати бюджет даремно.'),
 ('Обмеження за законом','Алкоголь, вейпи, послуги 18+','Мінімальний вік','Тут це не вибір, а вимога закону і правил Meta.'),
 ('Локальний бізнес','Салон, кав\'ярня, стоматологія','Гео: радіус 3–10 км від точки','Людина з іншого кінця міста навряд чи приїде. Звужуй місце, а не вік.'),
 ('Статистика вже показала','80–90% заявок дають жінки 30–45','Окрема кампанія на цей сегмент','Рішення на основі цифр, а не «мені здається». Спочатку дай рекламі 1–2 тижні.'),
 ('Тепла аудиторія','Писали в Direct, дивились відео, заходили на сайт','Ретаргетинг на тих, хто вже знає тебе','Така аудиторія маленька за визначенням, і це нормально: вона вже «тепла».'),
 ('Креатив під кожен сегмент','Мамам — «час для себе», студенткам — «знижка на перший візит»','Кожну рекламу — своїй аудиторії','Повідомлення влучає точніше, коли креатив і аудиторія збігаються.'),
]
NO=['«Мені здається, моя клієнтка — жінка 25–27»','Купа інтересів одночасно: манікюр + кава + мода','Звужувати до першого тесту, без жодних даних','Ділити маленький бюджет на крихітні аудиторії']
N=len(S)+4
css=open('style.css').read()
o=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
top=lambda n:f'<div class="nick">{NICK}</div><div class="num">{n:02d} / {N:02d}</div>'
o.append(f'''<section class="slide photo" id="s1" style="background-image:url(img/pine.jpg)">{top(1)}
<div class="panel"><span class="pill">таргет · аудиторія</span><h1>Коли звужувати аудиторію, а коли ні</h1><div class="line"></div>
<div class="lead">6 випадків, коли вік, стать і гео справді варто обмежити</div></div></section>''')
for k,(t,ex,nar,w) in enumerate(S,start=2):
    o.append(f'''<section class="slide light" id="s{k}">{top(k)}<div class="body">
<div class="bignum">{k-1:02d}</div><h2>{t}</h2>
<div class="card before plain"><span class="lbl">приклад</span><div class="txt">{ex}</div></div>
<div class="arrow">↓</div>
<div class="card after"><span class="lbl">звужуємо</span><div class="txt">{nar}</div></div>
<p class="why"><b>Чому:</b> {w}</p></div></section>''')
nos=''.join(f'<li><span class="x">✕</span>{t}</li>' for t in NO)
k=len(S)+2
o.append(f'''<section class="slide blue" id="s{k}">{top(k)}<div class="body">
<span class="pill">а тепер навпаки</span><h2 class="w">Коли НЕ варто звужувати</h2><ul class="check nolist">{nos}</ul>
<div class="cta">Спочатку тест ширше — потім звужуй за цифрами</div></div></section>''')
k+=1
o.append(f'''<section class="slide light" id="s{k}">{top(k)}<div class="body">
<span class="pill">важливо знати</span><h2 style="margin-top:30px">Технічні нюанси Meta</h2>
<div class="card info"><span class="lbl">advantage+ аудиторія</span><div class="txt2">Жорстко обмежує тільки гео, мінімальний вік, мови й виключення. Максимальний вік, стать та інтереси — лише підказки для алгоритму.</div></div>
<div class="card info"><span class="lbl">спеціальні категорії</span><div class="txt2">Реклама про роботу, житло, кредити та соціальні теми — націлювання за віком і статтю заборонене.</div></div>
<div class="tip"><span class="tl">порада</span>Meta оновлює налаштування — перевіряй в Ads Manager.</div></div></section>''')
o.append(f'''<section class="slide photo" id="s{N}" style="background-image:url(img/sun.jpg)">{top(N)}
<div class="panel"><span class="pill">потрібна допомога?</span><h1 class="fin">Не знаєш, кому показувати рекламу?</h1><div class="line"></div>
<div class="lead">Пиши в Direct — розберемо твою аудиторію разом</div></div></section></body></html>''')
open('carousel.html','w').write('\n'.join(o))
