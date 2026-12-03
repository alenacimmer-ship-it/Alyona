import base64, pathlib
D = pathlib.Path(__file__).parent
def b64(p): return "data:image/png;base64," + base64.b64encode((D/p).read_bytes()).decode()
KEVIN = b64("grinch_cover.png"); ME = b64("me_top.png")

SNOW = ("data:image/svg+xml;utf8," +
 "<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120'><g fill='none' stroke='%23c9dbf5' stroke-width='2' opacity='.35'>"
 "<g transform='translate(30 30)'><path d='M0-18V18M-15.6-9L15.6 9M-15.6 9L15.6-9'/><path d='M-4-14L0-10 4-14M-4 14L0 10 4 14'/></g>"
 "<g transform='translate(90 85)'><path d='M0-12V12M-10.4-6L10.4 6M-10.4 6L10.4-6'/></g></g></svg>")

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{background:#111;font-family:'Roboto',sans-serif}
.slide{width:1080px;height:1350px;position:relative;overflow:hidden;background:#0d1b38;margin-bottom:20px}
.cond{font-family:'Roboto Condensed',sans-serif}
.serif{font-family:'Cormorant Garamond',serif;font-style:italic;font-weight:500;color:#a9c8f0}
/* wall */
.wall{position:absolute;inset:0;background:
  repeating-linear-gradient(90deg,rgba(255,255,255,.025) 0 3px,transparent 3px 11px,rgba(0,0,0,.06) 11px 13px,transparent 13px 23px),
  linear-gradient(160deg,#1d3566 0%,#14284f 45%,#0b1834 100%)}
.grout{position:absolute;background:#dfe9f8;box-shadow:0 0 6px rgba(0,0,0,.4)}
.niche{position:absolute;left:270px;top:250px;width:685px;height:950px;background:#0a1530;overflow:hidden;box-shadow:0 0 0 6px #dfe9f8}
.back{position:absolute;left:55px;top:55px;right:55px;bottom:150px;
  background:radial-gradient(ellipse 70% 55% at 50% 12%,#3a62a8 0%,#1f3f7d 45%,#132a58 100%)}
.ceil{position:absolute;left:0;right:0;top:0;height:55px;background:linear-gradient(#0a1633,#203f78);clip-path:polygon(0 0,100% 0,calc(100% - 55px) 100%,55px 100%)}
.lamp{position:absolute;left:50%;top:18px;width:90px;height:14px;margin-left:-45px;background:#f4f8ff;border-radius:3px;transform:perspective(200px) rotateX(55deg);box-shadow:0 0 40px 18px rgba(190,215,255,.55)}
.sl{position:absolute;left:0;top:0;bottom:0;width:55px;background:linear-gradient(90deg,#08132b,#173264);clip-path:polygon(0 0,100% 55px,100% calc(100% - 150px),0 100%)}
.sr{position:absolute;right:0;top:0;bottom:0;width:55px;background:linear-gradient(270deg,#08132b,#1d3c74);clip-path:polygon(0 55px,100% 0,100% 100%,0 calc(100% - 150px))}
.floor{position:absolute;left:0;right:0;bottom:0;height:150px;clip-path:polygon(55px 0,calc(100% - 55px) 0,100% 100%,0 100%);
  background:repeating-linear-gradient(90deg,transparent 0 62px,rgba(0,0,0,.35) 62px 64px),
  linear-gradient(#2c4f8c,#5e86c4)}
.door{position:absolute;left:30px;top:180px;width:245px;height:1110px;
  clip-path:polygon(0 0,100% 70px,100% calc(100% - 90px),0 100%);
  background:repeating-linear-gradient(90deg,rgba(255,255,255,.03) 0 2px,transparent 2px 9px,rgba(0,0,0,.08) 9px 11px,transparent 11px 19px),
  linear-gradient(90deg,#16305f,#244a8c 70%,#1a3870)}
.doorEdge{position:absolute;left:263px;top:248px;width:12px;height:954px;background:linear-gradient(90deg,#0b1a3a,#132a55)}
.knob{position:absolute;left:12px;top:780px;width:30px;height:44px;border-radius:50%;background:radial-gradient(circle at 60% 35%,#c3d6f3,#3d5d96 60%,#1b2f58)}
.date{position:absolute;left:78px;top:255px;color:#fff;transform:skewY(16deg);transform-origin:left top}
.date b{display:block;font:400 92px/1 'Roboto',sans-serif}
.date span{display:block;font:400 42px/1 'Roboto',sans-serif;margin-top:6px}
.content{position:absolute;left:300px;top:300px;width:630px;height:800px}
h2{font-family:'Roboto Condensed';font-weight:800;color:#fff;font-size:80px;line-height:.98;letter-spacing:-.5px}
h2 .a,.a{color:#a9c8f0}
.bub{position:relative;background:linear-gradient(#ffffff 50%,#dbe7f8);border-radius:44px;padding:34px 40px 26px;color:#14213d;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.bub:after{content:"";position:absolute;left:-26px;bottom:-4px;width:70px;height:70px;background:#dfe9f8;clip-path:polygon(100% 0,100% 70%,0 100%,40% 55%)}
.bub .who{font:700 38px/1.1 'Roboto Condensed';margin-bottom:10px}
.bub .txt{font:400 42px/1.25 'Roboto'}
.bub .t{text-align:right;font:italic 400 30px 'Roboto';color:#2e4f8e;margin-top:10px}
.bub.me{background:linear-gradient(#a9c8f0,#7fa8e0);margin-left:90px;padding-right:56px!important}
.bub.me:after{left:auto;right:-26px;background:#80a9e0;transform:scaleX(-1)}
.card{background:#f3f7fd url("SNOW_DARK") ;padding:34px 38px;color:#111a2e;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.card .k{font:800 52px/1 'Roboto Condensed';margin-bottom:22px}
.card .v{font:400 42px/1.25 'Roboto'}
.sub{color:#fff;font:400 42px/1.22 'Roboto'}
.chip{display:inline-block;background:#cfe0f7;color:#1b2f58;font:700 26px/1 'Roboto Condensed';letter-spacing:4px;padding:16px 28px;border-radius:40px;text-transform:uppercase}
.brand{position:absolute;bottom:52px;left:0;right:0;text-align:center;color:#a9c8f0;font:500 24px 'Roboto Condensed';letter-spacing:6px;text-transform:uppercase;opacity:.75}
"""
SNOW_DARK = SNOW.replace("%23c9dbf5", "%236f8fc4")
CSS = CSS.replace("SNOW_DARK", SNOW_DARK)

BG={k: 'data:image/jpeg;base64,'+base64.b64encode((D/'bg'/(k+'.jpg')).read_bytes()).decode() for k in ['kraft','paper','stack','frame','balls','bluegifts']}
def door_slide(day, inner, bg=None):
    grouts = ""
    for x in (245, 600, 958):
        grouts += f'<div class="grout" style="left:{x}px;top:0;width:6px;height:1350px"></div>'
    for y in (230, 1210):
        grouts += f'<div class="grout" style="left:0;top:{y}px;width:1080px;height:6px"></div>'
    wall = f'<div class="wall"></div>{grouts}' if not bg else f'<div style="position:absolute;inset:0;background:url({BG[bg]}) center/cover"></div><div style="position:absolute;inset:0;background:linear-gradient(rgba(8,20,48,.35),rgba(8,20,48,.55))"></div>'
    return f'''<section class="slide">{wall}
<div class="niche"><div class="back"></div><div class="ceil"></div><div class="lamp"></div><div class="sl"></div><div class="sr"></div><div class="floor"></div></div>
<div class="doorEdge"></div>
<div class="door"><div class="knob"></div></div>
<div class="date"><b>{day}</b><span>грудня</span></div>
<div class="content">{inner}</div>
<div class="brand">адвент-календар таргетолога</div>
</section>'''

slides = []

# ---- cover
row = lambda letters, x, y: "".join(
    f'<div class="tile" style="left:{x+i*150}px;top:{y}px">{c}</div>' for i, c in enumerate(letters))
cover = f'''<section class="slide" style="background:#0d1b38 url({KEVIN}) center/cover">
<style>
.tile{{position:absolute;width:150px;height:176px;margin:-6px 0 0 -3px;background:rgba(235,242,253,.16);border:3px solid #fff;outline:2px solid rgba(235,242,253,.9);outline-offset:5px;
 display:flex;align-items:center;justify-content:center;font:900 120px/1 'Unbounded','Roboto Condensed';color:#fff;text-shadow:0 3px 14px rgba(10,25,60,.55);box-shadow:0 6px 18px rgba(0,0,0,.18)}}
.tile.p{{background:rgba(236,243,253,.95);color:#183a78;text-shadow:none}}
.tile.d{{background:#183a78;color:#eef4fd}}
.long{{position:absolute;left:383px;top:1018px;width:614px;height:186px;background:#ecf3fd;color:#183a78!important;border:3px solid #fff;outline:2px solid rgba(235,242,253,.9);outline-offset:5px;
 display:flex;align-items:center;justify-content:center;font-family:'Cormorant Garamond';font-style:italic;font-weight:600;font-size:104px;color:#eef4fd;box-shadow:0 6px 18px rgba(0,0,0,.25)}}
.lbl{{position:absolute;top:80px;color:#eef4fd;font:600 30px 'Roboto Condensed';letter-spacing:1px}}
</style>
<div class="lbl" style="left:95px">targeting</div><div class="lbl" style="right:95px">blog</div>
{row("АД",92,337).replace('class="tile"','class="tile p"')}{row("ВЕНТ-",242,512)}{row("КАЛЕН",92,685)}{row("ДАР",242,855)}

<div class="long">таргетолога</div>
</section>'''
# darken a couple of tiles like the original pattern
cover = cover.replace('style="left:92px;top:685px">К', 'style="left:92px;top:685px" data-d>К')
slides.append(cover.replace('class="tile" style="left:92px;top:685px" data-d', 'class="tile d" style="left:92px;top:685px"')
                   .replace('class="tile" style="left:842px;top:512px"', 'class="tile d" style="left:842px;top:512px"'))

slides.append(door_slide(1, '''
<div class="bub" style="margin-top:0"><div class="who">Клієнт:</div>
<div class="txt">Все ок, тільки зробіть, щоб реклама окупилась вже завтра</div><div class="t">10:14</div></div>
<div style="height:64px"></div>
<h2 style="font-size:90px">У подарунок</h2>
<div class="sub" style="margin-top:26px;font-size:46px;line-height:1.25"><span class="a cond" style="font-weight:700;font-size:54px">бюджет $3 на день,</span><br>500 заявок<br>до кінця тижня<br>та звіт «на вчора»</div>''', 'bluegifts'))

slides.append(door_slide(2, '''
<h2>Повідомлення<br>від клієнта<br><span class="a">о 23:47</span></h2>
<div class="bub" style="margin-top:60px"><div class="who">Клієнт:</div>
<div class="txt">А чому я не бачу свою рекламу? Вже 40 разів гортав стрічку</div><div class="t">23:47</div></div>''', 'balls'))

slides.append(door_slide(3, '''
<div class="card" style="margin-top:10px"><div class="k" style="margin-bottom:12px">Клієнт хоче:</div><div class="v" style="font-size:50px">300 заявок</div></div>
<div class="card" style="margin-top:28px"><div class="k" style="margin-bottom:12px">Дає бюджет:</div><div class="v" style="font-size:50px">$5</div></div>
<div class="card" style="margin-top:28px"><div class="k" style="margin-bottom:12px">І додає:</div><div class="v" style="font-size:50px">«ну ти ж профі»</div></div>''', 'kraft'))

slides.append(door_slide(4, '''
<div class="sub cond" style="font-size:46px;line-height:1.1">Рекламний кабінет<br>заблокували.<br><b class="a" style="font-weight:800">Причина: просто так</b></div>
<div style="margin-top:54px;transform:rotate(-3deg);background:#fff;padding:22px;box-shadow:0 14px 34px rgba(0,0,0,.45)">
 <div style="background:#eef3fa;padding:30px 30px 34px;color:#1c2b45">
  <div style="display:flex;align-items:center;gap:16px;font:700 30px 'Roboto'"><span style="font-size:44px;color:#0866ff">∞</span>Meta Business Suite</div>
  <div style="font:700 36px/1.2 'Roboto';margin-top:22px">Ваш рекламний акаунт обмежено</div>
  <div style="font:400 30px/1.3 'Roboto';margin-top:14px;color:#3d4d68">Ми розглянемо вашу апеляцію протягом 1–∞ робочих днів 🙂</div>
  <div style="margin-top:24px;display:inline-block;background:#0866ff;color:#fff;font:600 28px 'Roboto';padding:14px 26px;border-radius:10px">Подати апеляцію (знову)</div>
 </div></div>''', 'stack'))

slides.append(door_slide(5, '''
<h2>Заявки<br>з реклами<br><span class="a">без креативів</span></h2>
<div class="card" style="margin-top:50px"><div class="k">Ціль:</div><div class="v">1000 лідів до Нового року.<br>Фото товару будуть… колись.</div></div>''', 'paper'))

slides.append(door_slide(6, '''
<h2><span class="a">Коментар</span><br>під рекламою</h2>
<div class="bub" style="margin-top:44px;padding:26px 36px 20px"><div class="txt">Ціна?</div><div class="t">14:24</div></div>
<div class="bub me" style="margin-top:34px;padding:26px 36px 20px"><div class="txt">Вказана на банері та в описі 🙂</div><div class="t" style="color:#14213d">14:25</div></div>
<div class="bub" style="margin-top:34px;padding:26px 36px 20px;width:330px"><div class="txt">+</div><div class="t">14:26</div></div>''', 'bluegifts'))

slides.append(door_slide(7, '''
<h2>Термінова<br>задача<br><span class="a">на п’ятницю<br>о 17:59</span></h2>
<div class="bub" style="margin-top:46px"><div class="who">Клієнт:</div>
<div class="txt">Давай змінимо аудиторію, креатив і бюджет. Але щоб реклама працювала так само добре 🙏</div><div class="t">17:59</div></div>''', 'balls'))

slides.append(door_slide(8, '''
<h2><span class="a">Нова</span><br>стратегія<br>просування</h2>
<div class="sub" style="margin-top:26px">Бо кум сказав, що таргет<br>уже не працює, а сусід<br>у TikTok мільйон заробив</div>
<div class="card" style="margin-top:44px;transform:rotate(2deg)"><div class="k" style="margin-bottom:14px">План:</div><div class="v">Перезапустити все.<br>Знову. 🔁</div></div>''', 'stack'))

# ---- wishes
wishes = f'''<section class="slide" style="background:url({BG['frame']}) center/cover">
<div style="position:absolute;left:215px;right:170px;top:290px;color:#fff;text-align:center">
 <div class="cond" style="font:900 100px/0.95 'Roboto Condensed';text-shadow:0 4px 24px rgba(0,0,0,.35)">Зі святами,<br><span style="color:#a9c8f0">таргетологу!</span></div>
 <div class="cond" style="font:800 56px 'Roboto Condensed';margin-top:44px">Бажаю тобі:</div>
 <div style="margin-top:26px;font:400 33px/1.45 'Roboto';color:#e6eefb">
  <span style="color:#a9c8f0">★</span>&nbsp; Кабінетів без блокувань.<br><br>
  <span style="color:#a9c8f0">★</span>&nbsp; Ціни за ліда, що тільки падає.<br><br>
  <span style="color:#a9c8f0">★</span>&nbsp; Клієнтів, які дають креативи<br>вчасно.<br><br>
  <span style="color:#a9c8f0">★</span>&nbsp; Модерації за 5 хвилин,<br>а не 5 днів.
 </div>
</div>
</section>'''
slides.append(wishes)

# ---- CTA (her format)
cta = f'''<section class="slide">
<div style="position:absolute;left:0;top:0;width:1080px;height:760px;background:url({ME}) top/1080px auto no-repeat"></div>
<div style="position:absolute;left:0;top:300px;width:1080px;height:470px;background:linear-gradient(rgba(13,27,56,0),#0d1b38 92%)"></div>
<div style="position:absolute;left:72px;right:72px;top:700px">
 <div class="chip">а якщо серйозно</div>
 <div class="cond" style="margin-top:44px;font:800 66px/1.1 'Roboto Condensed';color:#fff">Хочеш, щоб у 2027 реклама приносила <span class="serif" style="font-size:78px">заявки,</span> а не нерви?</div>
 <div style="width:110px;height:4px;background:#a9c8f0;margin:44px 0"></div>
 <div style="font:400 38px/1.45 'Roboto Condensed';color:#e6eefb">Беру на себе все з цього календаря: налаштую таргет, знайду твою аудиторію і подбаю, щоб кабінет працював, а не «на перевірці».</div>
 <div style="margin-top:40px;font:400 40px 'Roboto Condensed';color:#e6eefb"><span class="serif" style="font-size:44px">Пиши</span> «ТАРГЕТ» у директ →</div>
</div>
</section>'''
slides.append(cta)

html = f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,400;0,500;0,700;1,400&family=Roboto+Condensed:wght@400;500;600;700;800;900&family=Cormorant+Garamond:ital,wght@1,500;1,600&family=Unbounded:wght@900&display=block" rel="stylesheet">
<style>{CSS}</style></head><body>{"".join(slides)}</body></html>'''
(D/"carousel.html").write_text(html)
print(len(slides))
