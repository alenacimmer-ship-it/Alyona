T={
'claude':('background:url(img/claude.jpg) center/112% no-repeat',''),
'gpt':('background:linear-gradient(145deg,#2f2f2f,#0d0d0d)','G'),
'pin':('background:linear-gradient(145deg,#e60023,#a3001a)','P'),
'notes':('background:linear-gradient(180deg,#f6c945 0 28%,#fbf8ef 28%);color:#8a7a55','≡'),
'ds':('background:linear-gradient(145deg,#5b7cff,#3a4fd8)','D'),
'grok':('background:linear-gradient(145deg,#2a2a2a,#000)','Ø'),
'banana':('background:linear-gradient(145deg,#ffe066,#f4a63a);color:#5b3a12','B'),
'fcc':('background:linear-gradient(145deg,#8e3fd6,#4b1585)','F'),
'garmash':('background:linear-gradient(145deg,#2b2620,#14110d);color:#e6c483','G'),
'lr':('background:linear-gradient(145deg,#1f6fd6,#0b2f6b)','Lr'),
'tezza':('background:#f3ecd6;color:#b8402f','T'),
'meitu':('background:linear-gradient(145deg,#ff5a6e,#d81e48)','M'),
'remini':('background:linear-gradient(145deg,#b8332f,#7b1916)','R'),
'edits':('background:#0e0e10','<span style="background:linear-gradient(90deg,#d042c9,#ff8a3d);-webkit-background-clip:text;color:transparent">ⅠⅠ</span>'),
'vn':('background:#f7f5f2;color:#111;font-family:Montserrat;font-size:56px;font-weight:600','VN'),
'canva':('background:linear-gradient(145deg,#1fc4d6,#7d2ae8);font-style:italic','C'),
'figma':('background:#fbfbfb','<span style="display:grid;grid-template-columns:30px 30px"><i style="width:30px;height:30px;background:#f24e1e;border-radius:15px 0 0 15px"></i><i style="width:30px;height:30px;background:#ff7262;border-radius:0 15px 15px 0"></i><i style="width:30px;height:30px;background:#a259ff;border-radius:15px 0 0 15px"></i><i style="width:30px;height:30px;background:#1abcfe;border-radius:15px"></i><i style="width:30px;height:30px;background:#0acf83;border-radius:15px 0 15px 15px"></i></span>'),
'layout':('background:linear-gradient(145deg,#f58529,#dd2a7b 50%,#8134af)','▦'),
'px':('background:#1f1f24;font-family:Montserrat;font-size:62px;font-weight:500','px'),
'ads':('background:linear-gradient(145deg,#2d88ff,#0a5bd6)','▲'),
}
S=[
 ('navy','01 · ідеї','звідки беру натхнення','Ідеї <i>та сценарії</i>',[('claude','Claude','сценарії reels, хуки<br>та підписи моїм голосом'),('gpt','ChatGPT','мозковий штурм ідей,<br>контент-план на місяць'),('pin','Pinterest','референси, естетика<br>та мудборди'),('notes','Notes','банк ідей, який завжди<br>під рукою')],None),
 ('navy','02 · ai','коли треба другий погляд','AI, <i>який думає</i><br>разом зі мною',[('ds','DeepSeek','аналіз трендів, структура<br>довгих постів'),('grok','Grok','свіжі тренди з X<br>та генерація картинок'),('banana','Banana Pro','AI-візуали, обкладинки<br>та зміна фону на фото')],None),
 ('navy','03 · зйомка','кадр вирішує все','Знімаю <i>красиво</i>',[('fcc','Final Cut Camera','ручні налаштування:<br>фокус, експозиція, баланс'),('garmash','Garmash','суфлер — говорю в камеру<br>без шпаргалок')],'white_s'),
 ('navy','04 · фото','єдиний стиль профілю','Обробка <i>фото</i>',[('lr','Lightroom','мої пресети та кольорокорекція'),('tezza','Tezza','естетичні фільтри для фото й відео'),('meitu','Meitu · Peachy','делікатна ретуш обличчя та фігури'),('remini','Remini','покращую якість старих фото')],None),
 ('navy','05 · монтаж','reels за 15 хвилин','Монтаж <i>відео</i>',[('edits','Edits','швидкий монтаж reels<br>і трендові переходи'),('vn','VN','детальний монтаж, субтитри,<br>робота з музикою'),('garmash','Garmash','фільтри та кольорокорекція<br>для відео')],None),
 ('navy','06 · дизайн','каруселі, сторіз, обкладинки','Дизайн <i>і верстка</i>',[('canva','Canva','каруселі, обкладинки reels,<br>шаблони сторіз'),('figma','Figma','візуал профілю та<br>складніші макети'),('layout','Layout','колажі з кількох фото<br>за секунди')],None),
 ('navy','07 · ресурси','коли контенту мало','Стоки <i>та реклама</i>',[('px','Pixabay','безкоштовні відео, фото<br>та музика'),('ads','Ads Manager','запуск реклами та<br>статистика просування')],'red_s'),
]
css=open('style.css').read()
out=['<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&family=Montserrat:wght@300;400;500;600&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>']
out.append('''<section class="slide photo" id="s1" style="background-image:url(img/red.jpg)"><div class="dim"></div>
<div class="top light"><span>content kit</span><span>01 / 09</span></div>
<div class="cover center"><div class="tag">мій телефон · вкладка «блог»</div>
<h1>Додатки,<br>без яких я<br><i>не створюю</i><br>контент</h1>
<div class="sub light">// збережи, щоб потім не шукати</div></div></section>''')
for n,(th,lab,kick,title,apps,pol) in enumerate(S,start=2):
    rows=''.join(f'<div class="app"><div class="tile" style="{T[k][0]}">{T[k][1]}</div><div><div class="name">{nm}</div><div class="desc">{d}</div></div></div>' for k,nm,d in apps)
    polh=''
    out.append(f'''<section class="slide {'photo' if pol else th}" id="s{n}" {f'style="background-image:url(img/{pol[:-2]}.jpg)"' if pol else ''}>{'<div class="dim"></div>' if pol else ''}<div class="top"><span>{lab}</span><span>0{n} / 09</span></div>
<div class="content"><div class="kicker">{kick}</div><h2>{title}</h2><div class="bar"></div><div class="apps">{rows}</div></div>{polh}
<div class="bottom"><span>♡ збережи</span><span>гортай →</span></div></section>''')
out.append('''<section class="slide photo" id="s9" style="background-image:url(img/white.jpg)"><div class="dim"></div>
<div class="top light"><span>content kit</span><span>09 / 09</span></div>
<div class="cover center"><div class="tag">а тепер ти</div>
<h1 style="font-size:104px">Який додаток<br><i>ти б додала</i><br>у цей список?</h1>
<div class="sub light">напиши в коментарях ↓<br>і збережи, щоб не загубити</div>
<div style="margin-top:44px"><span class="pill">♡ зберегти · ↗ поділитись</span></div></div></section></body></html>''')
open('carousel.html','w').write('\n'.join(out))
