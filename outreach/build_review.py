import json, html, sys, os, datetime as dt
sys.path.insert(0, '.')
from content import W
E = html.escape
DAYNAME = lambda d: dt.date.fromisoformat(d).strftime("%a %-d %b")
def plats(p):
    if p["fmt"] == "carousel":
        out = ["Instagram carousel", "Threads"]
    else:
        out = ["YouTube Short", "Instagram Reel", "Threads"]
    if "x" in p: out.append("X (text only)")
    return out
cards = []
for p in W:
    d = f"week1/{p['slug']}"
    if p["fmt"] == "carousel":
        media = "<div class=scroller>" + "".join(f"<img loading=lazy src='{d}/slide{i}.png' alt='Slide {i}'>" for i in range(1, len(p['slides'])+1)) + "</div>"
    else:
        media = f"<video controls playsinline preload=metadata src='{d}/short.mp4' poster='{d}/frame1.png'></video>"
    caps = [("Instagram caption", p["caption_ig"]), ("Threads post", p["threads"])]
    if "title" in p: caps.insert(0, ("YouTube Short title", p["title"]))
    if "x" in p: caps.append(("X post", p["x"]))
    capshtml = "".join(f"<div class=cap><div class=caph><b>{E(k)}</b><span class=n>{len(v)} chars</span><button type=button class=copy>Copy</button></div><pre>{E(v)}</pre></div>" for k, v in caps)
    cards.append(f"<article><header><h3>{E(DAYNAME(p['day']))} · 7:00 pm</h3><span class=tag>{E(p['paper'])}</span></header>"
                 f"<p class=pl>{E(' · '.join(plats(p)))}</p><div class=grid><div class=media>{media}</div><div class=caps>{capshtml}</div></div></article>")
n_x = sum(1 for p in W if "x" in p)
page = f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>GATE site posts: week 1 for approval</title>
<meta name="claude:search" content="A review page of one week of social media posts for a free GATE exam topic-ranking website. Each day shows Instagram carousel slides or a short vertical video, with the captions for Instagram, Threads, YouTube and X and copy buttons. It works like a content calendar or approval queue.">
<link rel=preconnect href=https://fonts.googleapis.com><link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;800&display=swap" rel=stylesheet>
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#16181c);--ink:light-dark(#1a1817,#eeebe6);--mut:light-dark(#5f5a55,#a8a39a);--line:light-dark(#e4dfd8,#2c2f35);--acc:light-dark(#0d7680,#4fc3cc);--soft:light-dark(#f6f3ef,#1f2227)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 'Libre Franklin',system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1240px;margin:0 auto;padding:28px 18px 60px}}
h1{{font-size:clamp(30px,5vw,46px);line-height:1.05;font-weight:800;margin:0 0 12px}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style></head><body><main>
<style>.lede{{max-width:70ch;color:var(--mut)}}.sum{{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0 30px}}.sum div{{background:var(--soft);padding:14px 18px;border-radius:10px}}.sum b{{display:block;font-size:26px;font-weight:800;color:var(--acc)}}</style>
<h1>Week 1 posts, ready for your yes</h1>
<p class=lede>Seven days, 26 Dec to 1 Jan, one GATE finding a day. Every number comes from the site's own question-by-question data. Nothing is scheduled until you approve the week; if anything should change, say which day.</p>
<div class=sum><div><b>4</b>Instagram carousels</div><div><b>3</b>Shorts, also as Reels</div><div><b>7</b>Threads posts</div><div><b>{n_x}</b>X posts, text only ({n_x*5} free vidIQ credits)</div></div>
<style>article{{border-top:1px solid var(--line);padding:26px 0}}article header{{display:flex;gap:12px;align-items:center}}h3{{margin:0;font-size:22px;font-weight:800}}.tag{{border:1.5px solid var(--acc);color:var(--acc);border-radius:99px;padding:1px 10px;font-size:13px;font-weight:600}}.pl{{margin:4px 0 14px;color:var(--mut);font-size:14px}}
.grid{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px}}@media(max-width:820px){{.grid{{grid-template-columns:minmax(0,1fr)}}}}
.scroller{{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding-bottom:6px}}.scroller img{{width:min(78%,420px);flex:none;scroll-snap-align:start;border-radius:8px}}
video{{width:min(100%,300px);border-radius:10px;background:#000;display:block}}
.cap{{background:var(--soft);border-radius:10px;padding:12px 14px;margin-bottom:10px}}.caph{{display:flex;gap:10px;align-items:center;font-size:14px}}.caph .n{{color:var(--mut);margin-right:auto}}
pre{{white-space:pre-wrap;font:15px/1.5 'Libre Franklin',sans-serif;margin:8px 0 0}}
button{{font:inherit;font-size:14px;min-height:36px;padding:0 14px;border-radius:8px;border:1px solid var(--line);background:var(--bg);color:var(--ink);cursor:pointer}}button:focus-visible{{outline:2px solid var(--acc)}}</style>
{''.join(cards)}
<style>footer{{border-top:1px solid var(--line);padding-top:20px;color:var(--mut);font-size:14px}}</style>
<footer>Shorts are silent with on-screen text (no paid voiceover). Instagram captions say "link in bio" because Instagram captions don't make links clickable; Threads posts carry the link. X posts carry no link to keep within the free credits.</footer>
</main>
<script>{{for(const b of document.querySelectorAll('.copy'))b.addEventListener('click',async()=>{{const t=b.closest('.cap').querySelector('pre').textContent;try{{await navigator.clipboard.writeText(t);b.textContent='Copied'}}catch(e){{b.textContent='Select and copy'}}setTimeout(()=>b.textContent='Copy',1600)}})}}</script>
</body></html>"""
open('index.html', 'w').write(page)
files = ['index.html'] + sorted(os.path.join(r, f) for r, _, fs in os.walk('week1') for f in fs if f.endswith(('.png','.mp4')) and not (f.startswith('frame') and f!='frame1.png'))
json.dump([{"as": f, "path": os.path.abspath(f)} for f in files], open('files.json','w'))
print(len(files), sum(os.path.getsize(f) for f in files)//1024, "KB")
