NICK='@alyonatsymmer'
S=[ # title, wrong, right, why, tip
 ('Запуск без чіткої цілі','«Просто запусти рекламу, щоб було більше людей»','Ціль кампанії — повідомлення або заявки','Алгоритм шукає людей, які з найбільшою ймовірністю зроблять саме ту дію, яку ти обрала.','Ціль = дія, яку має зробити клієнт.'),
 ('Кнопка «Просувати»','Просування поста прямо з Instagram','Кампанія в Ads Manager з налаштуваннями','В Ads Manager більше контролю: аудиторії, місця показу, тести креативів і детальна статистика.','Для тесту ок, для заявок — Ads Manager.'),
 ('Звуження «на відчуття»','Жінки 25–27, бо «мені здається, це моя аудиторія»','Обмеження тільки там, де є причина','Стать, вік і гео звужуй, коли продукт справді лише для них, так вимагає закон або так показала статистика.','Спочатку ширше, потім звужуй за цифрами.'),
 ('Один креатив на всю кампанію','Одна картинка — і чекаю результату','3–5 різних креативів у тесті','Заздалегідь ніхто не знає, що спрацює. Тест показує, на що реагує саме твоя аудиторія.','Різні гачки, формати і перші кадри.'),
 ('Вимкнути через добу','«Заявок немає — вимикаю»','Даю кампанії кілька днів на навчання','Перші дні алгоритм тільки вчиться. Кожна суттєва правка запускає навчання заново.','Не змінюй налаштування щодня.'),
 ('Реклама веде в «порожній» профіль','Профіль без відгуків, цін і зрозумілої шапки','Шапка, відгуки й ціни в актуальних','Перед тим як написати, людина заходить у профіль. Якщо там незрозуміло — вона йде.','Перевір профіль очима нового клієнта.'),
 ('Повільна відповідь на заявку','Відповідаю наступного дня','Відповідаю протягом години','Поки ти мовчиш, клієнт пише конкурентам. Тепла заявка швидко «охолоняє».','Налаштуй швидкі відповіді в Direct.'),
]
N=len(S)+3
css=open('style.css').read()
o=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&family=Roboto:wght@400;500;700&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
top=lambda n:f'<div class="nick">{NICK}</div><div class="num">{n:02d} / {N:02d}</div>'
o.append(f'''<section class="slide photo" id="s1" style="background-image:url(img/river.jpg)">{top(1)}
<div class="panel"><span class="pill">таргет · бюджет</span><h1>7 помилок, через які реклама зливає бюджет</h1><div class="line"></div>
<div class="lead">Перевір, чи немає їх у твоїй рекламі</div></div></section>''')
for k,(t,b,a,w,tip) in enumerate(S,start=2):
    o.append(f'''<section class="slide light" id="s{k}">{top(k)}<div class="body">
<div class="bignum">{k-1:02d}</div><h2>{t}</h2>
<div class="card before"><span class="lbl">помилка</span><div class="txt">{b}</div></div>
<div class="arrow">↓</div>
<div class="card after"><span class="lbl">як треба</span><div class="txt">{a}</div></div>
<p class="why"><b>Чому так:</b> {w}</p>
<div class="tip"><span class="tl">порада</span>{tip}</div></div></section>''')
items=''.join(f'<li><span class="box"></span>{s[0]}</li>' for s in S)
o.append(f'''<section class="slide blue" id="s{N-1}">{top(N-1)}<div class="body">
<span class="pill">чек-лист</span><h2 class="w">Знайшла в себе хоч одну?</h2><ul class="check">{items}</ul>
<div class="cta">Збережи і перевір свою рекламу перед наступним запуском</div></div></section>''')
o.append(f'''<section class="slide photo" id="s{N}" style="background-image:url(img/park.jpg)">{top(N)}
<div class="panel"><span class="pill">потрібна допомога?</span><h1 class="fin">Налаштую рекламу, яка приносить заявки</h1><div class="line"></div>
<div class="lead">Пиши в Direct — розберемо твою рекламу разом</div></div></section></body></html>''')
open('carousel.html','w').write('\n'.join(o))
