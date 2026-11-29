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
for _k in ['banana', 'canva', 'capcut', 'chatgpt', 'deepseek', 'edits', 'figma', 'garmash', 'gemini', 'grok', 'layout', 'meitu', 'meta', 'notion', 'peachy', 'pixabay', 'remini', 'vn']:
    T[_k]=(f'background:url(img/icons/{_k}.png) center/cover no-repeat','')
S=[ # (tag, title, sub, apps, photo)
 ('ідеї','Ідеї та сценарії','Звідки беру натхнення і як пишу тексти',[('claude','Claude','сценарії reels, хуки та підписи моїм голосом'),('chatgpt','ChatGPT','мозковий штурм ідей, контент-план на місяць'),('notion','Notion','банк ідей і контент-план в одному місці'),('pin','Pinterest','референси, естетика та мудборди')],None),
 ('ai','ШІ-помічники','Коли потрібен другий погляд',[('gemini','Gemini','пошук інформації та робота з фото'),('deepseek','DeepSeek','аналіз трендів, структура довгих постів'),('grok','Grok','свіжі тренди з X та генерація картинок'),('banana','Banana Pro','AI-візуали, обкладинки, зміна фону')],None),
 ('фото','Обробка фото','Єдиний стиль профілю',[('meitu','Meitu','делікатна ретуш обличчя'),('peachy','Peachy','корекція фігури'),('remini','Remini','покращую якість старих фото')],None),
 ('монтаж','Монтаж відео','Reels за 15 хвилин',[('capcut','CapCut','монтаж, субтитри, шаблони reels'),('edits','Edits','швидкий монтаж і трендові переходи'),('vn','VN','детальний монтаж і робота з музикою'),('garmash','Garmash','суфлер, фільтри та кольорокорекція')],None),
 ('дизайн','Дизайн і верстка','Каруселі, сторіз, обкладинки',[('canva','Canva','каруселі, обкладинки reels, шаблони сторіз'),('figma','Figma','візуал профілю та складніші макети'),('layout','Layout','колажі з кількох фото за секунди')],None),
 ('ресурси','Стоки та реклама','Коли контенту мало',[('pixabay','Pixabay','безкоштовні відео, фото та музика'),('meta','Meta Ads Manager','запуск реклами та статистика')],None),
]
css=open('style.css').read()
head='<!doctype html><html lang="uk"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400;500;700;800&display=swap" rel="stylesheet"><style>'+css+'</style></head><body>'
out=[head]
def rows(apps): return ''.join(f'<div class="app"><div class="tile" style="{T[k][0]}">{T[k][1]}</div><div><div class="name">{nm}</div><div class="desc">{d}</div></div></div>' for k,nm,d in apps)
num=lambda n:f'<div class="nick">@alyonatsymmer</div><div class="num">{n:02d} / 08</div>'
out.append(f'''<section class="slide photo" id="s1" style="background-image:url(img/sun.jpg)">{num(1)}
<div class="panel"><h1 style="margin-top:0">Додатки, без яких я не створюю контент</h1><div class="line"></div>
<div class="lead">Збережи, щоб потім не шукати →</div></div></section>''')
for n,(tag,title,sub,apps,ph) in enumerate(S,start=2):
    if ph:
        out.append(f'''<section class="slide photo" id="s{n}" style="background-image:url(img/{ph}.jpg)">{num(n)}
<div class="panel"><span class="pill">{tag}</span><h2>{title}</h2><div class="line"></div><div class="apps">{rows(apps)}</div></div></section>''')
    else:
        out.append(f'''<section class="slide blue" id="s{n}">{num(n)}<div class="content"><span class="pill">{tag}</span><h2>{title}</h2><div class="line"></div>
<div class="lead">{sub}</div><div class="apps n{len(apps)}">{rows(apps)}</div></div><div class="foot">збережи · гортай →</div></section>''')
out.append(f'''<section class="slide photo" id="s8" style="background-image:url(img/white.jpg)">{num(8)}
<div class="panel"><span class="pill">а тепер ти</span><h1>Який додаток ти б додала у цей список?</h1><div class="line"></div>
<div class="lead">Напиши в коментарях ↓ і збережи, щоб не загубити</div></div></section></body></html>''')
open('carousel.html','w').write('\n'.join(out))
