"""python page.py: site/index.html, one page with every picture and clip inside it.
His target pictures are not put in: git must not carry them. The page reads them from ../src/ when they are there."""
import base64, os, skia
BASE = os.path.abspath(__file__).rsplit('/', 2)[0]
TOYS = [('heroine', 'Purple heroine', '02-purple-heroine.png', 'Hair lines a little busier than the picture.', 'In pieces the skirt flares less and the hair swings as one part.'),
        ('soldier', 'Green soldier', '01-green-soldier.png', 'Trousers hang straighter over the boots. Laces are smaller.', 'In pieces the knee folds go plain when the leg bends.'),
        ('robot', 'Retro robot', '04-retro-robot.png', 'Arms a little wider than the picture.', 'Pieces and full drawing match. Nothing on him has to stretch.'),
        ('wooden', 'Wooden boy', '06-wooden-boy.png', 'Eyes have more white. The front hair has more lines.', 'Pieces and full drawing match.'),
        ('bunny', 'Bunny adventurer', '03-bunny-adventurer.png', 'Side curls are simpler. Straps are duller.', 'In pieces each ear turns as one part, so it cannot bend along its length.'),
        ('monster', 'Rainbow monster', '05-rainbow-monster.png', 'The weakest of the six. Smoother than the picture: the painted swirls on arms and legs are missing, and the jaw is squarer.', 'In pieces there is a faint ring at the elbow and hip.')]


def pic(im, q=84): return 'data:image/webp;base64,' + base64.b64encode(bytes(im.encodeToData(skia.kWEBP, q))).decode()
def png(f): return skia.Image.open(f)
def film(f): return 'data:video/mp4;base64,' + base64.b64encode(open(f, 'rb').read()).decode()


def build():
    o = []
    for n, title, src, weak, pieces in TOYS:
        d = f'{BASE}/out/{n}/'; m = png(d + 'match.png'); w = m.width() // 2
        ours = m.makeSubset(skia.IRect.MakeXYWH(w, 0, w, m.height()))
        v = ''.join(f'<figure><video src="{film(d + k + ".mp4")}" autoplay loop muted playsinline controls></video><figcaption>{k.title()}</figcaption></figure>' for k in ('run', 'fly'))
        o.append(f'''<section id="{n}"><h2>{title}</h2>
<div class="two"><figure><img src="../src/{src}" alt="Target picture of the {title.lower()}" onerror="this.replaceWith(Object.assign(document.createElement('p'),{{className:'gone',textContent:'Your picture is not in git. Put the src folder next to site to see it here.'}}))"><figcaption>Your picture</figcaption></figure>
<figure><img src="{pic(ours)}" alt="{title}, drawn in code"><figcaption>Drawn in code</figcaption></figure></div>
<p class="weak">{weak}</p>
<figure><img src="{pic(png(d + 'poses.png'))}" alt="Idle, aim, walk, run, fly, kneel"><figcaption>Idle, aim, walk / run, fly, kneel</figcaption></figure>
<div class="two">{v}</div>
<figure><img src="{pic(png(d + 'faces.png'))}" alt="Happy, angry, hurt, knocked out"><figcaption>Happy, angry, hurt, knocked out</figcaption></figure>
<figure class="scroll"><img class="real" src="{pic(png(d + 'small.png'), 95)}" alt="Six poses at 90 px on three backdrops"><figcaption>90 px, game size</figcaption></figure>
<figure class="scroll"><img src="{pic(png(d + 'pieces.png'))}" alt="Full drawing above, game pieces below"><figcaption>Top: full drawing. Bottom: the game pieces. {pieces}</figcaption></figure></section>''')
    nav = ''.join(f'<a href="#{t[0]}">{t[1]}</a>' for t in TOYS)
    h = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Six toys drawn in code</title><style>
:root{{--bg:#333;--ink:#f2efe9;--dim:#b9b4ab;--gold:#f5a524}}*{{box-sizing:border-box}}html{{scroll-behavior:smooth;scroll-padding-top:60px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Segoe UI",system-ui,sans-serif}}main{{max-width:1240px;margin:0 auto;padding:20px 16px 80px}}
h1{{font-size:28px;margin:12px 0 4px}}h2{{font-size:24px;margin:0 0 12px}}p{{margin:4px 0 14px}}section{{padding-top:44px;margin-top:44px;border-top:1px solid #555}}
nav{{position:sticky;top:0;z-index:2;background:#262626;display:flex;gap:18px;overflow-x:auto;padding:12px 16px;white-space:nowrap}}nav a{{color:var(--gold);text-decoration:none}}nav a:hover,nav a:focus-visible{{text-decoration:underline}}
figure{{margin:0 0 22px}}img,video{{display:block;width:100%;height:auto}}figcaption{{color:var(--dim);font-size:14px;margin-top:6px}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.scroll{{overflow-x:auto}}.scroll img{{min-width:900px}}.scroll img.real{{width:auto;min-width:0;max-width:none}}.weak{{color:var(--gold)}}.gone{{display:grid;place-items:center;text-align:center;aspect-ratio:1096/1435;margin:0;padding:20px;border:1px dashed #777;color:var(--dim)}}
</style></head><body><nav>{nav}</nav><main><h1>Six toys drawn in code</h1><p>Every shape is code. Yellow text says where the drawing falls short.</p>{''.join(o)}</main></body></html>'''
    os.makedirs(BASE + '/site', exist_ok=True); f = BASE + '/site/index.html'; open(f, 'w').write(h); print('page', round(os.path.getsize(f) / 1e6, 2), 'MB')


if __name__ == '__main__': build()
