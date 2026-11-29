NICK='@alyonatsymmer'
S=[ # title, before, after, why, tip
 ('Пиши результат, а не склад','Крем із цинком і ніацинамідом','Чиста шкіра без висипань за 21 день','Людина платить не за інгредієнти, а за зміну у своєму житті.','Перший рядок — що отримає клієнт.'),
 ('Замість «є місця» — конкретика','Є вільні віконця на манікюр','Субота, 10:00 — останнє вільне віконце','Конкретний час легко уявити у своєму дні, тому легше записатись.','Дата, час, кількість — цифрами.'),
 ('Одна реклама — одна пропозиція','Знижки, подарунки, консультації та акції','Безкоштовна консультація на 20 хвилин','Коли варіантів забагато, людина відкладає рішення «на потім».','Один оффер і одна кнопка.'),
 ('Говори з людиною, а не про себе','Ми надаємо якісні послуги таргетингу','Ти отримаєш готову рекламу і план на місяць','У стрічці кожен думає про себе. «Ти» читається як особиста розмова.','Слів «ти» має бути більше, ніж «ми».'),
 ('Гачок у першому кадрі','Привіт, мене звати Альона, я таргетолог','Реклама зливає бюджет? Перевір ці 3 речі','Нова аудиторія вас не знає — її зупиняє біль або вигода, а не знайомство.','Представлення — в кінці відео.'),
 ('Живе фото замість стоку','Ідеальна картинка з фотобанку','Твоє фото з роботи, процес, результат','Стоки впізнають і гортають. Справжні люди викликають довіру.','Знімай себе, команду і клієнтів.'),
 ('Покажи, з чим порівнювати','Курс — 990 грн','Курс — 990 грн замість 1500 грн','Перше число стає точкою відліку, і нова ціна здається вигіднішою.','Стара ціна поруч з новою.'),
]
N=len(S)+3
css=open('style.css').read()
o=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
top=lambda n:f'<div class="nick">{NICK}</div><div class="num">{n:02d} / {N:02d}</div>'
o.append(f'''<section class="slide photo" id="s1" style="background-image:url(img/walk.jpg)">{top(1)}
<div class="panel"><span class="pill">таргет · креативи</span><h1>Переписую рекламу: було → стало</h1><div class="line"></div>
<div class="lead">7 правок, після яких по рекламі клікають більше</div></div></section>''')
for k,(t,b,a,w,tip) in enumerate(S,start=2):
    o.append(f'''<section class="slide light" id="s{k}">{top(k)}<div class="body">
<div class="bignum">{k-1:02d}</div><h2>{t}</h2>
<div class="card before"><span class="lbl">було</span><div class="txt">{b}</div></div>
<div class="arrow">↓</div>
<div class="card after{' withimg' if 'стоку' in t else ''}"><span class="lbl">стало</span><div class="txt">{a}</div>{'<img class="thumb" src="img/thumb.jpg">' if 'стоку' in t else ''}</div>
<p class="why"><b>Чому працює:</b> {w}</p>
<div class="tip"><span class="tl">порада</span>{tip}</div></div></section>''')
items=''.join(f'<li><span class="box"></span>{s[0]}</li>' for s in S)
o.append(f'''<section class="slide blue" id="s{N-1}">{top(N-1)}<div class="body">
<span class="pill">чек-лист</span><h2 class="w">Перевір свою рекламу перед запуском</h2><ul class="check">{items}</ul>
<div class="cta">Збережи, щоб мати під рукою перед кожним запуском</div></div></section>''')
o.append(f'''<section class="slide photo" id="s{N}" style="background-image:url(img/pine.jpg)">{top(N)}
<div class="panel"><span class="pill">давай знайомитись</span><h1 class="fin">Я Альона — таргетолог Instagram &amp; Facebook</h1><div class="line"></div>
<div class="lead">Хочеш рекламу, яка приносить заявки, а не просто перегляди? Пиши в Direct</div></div></section></body></html>''')
open('carousel.html','w').write('\n'.join(o))
