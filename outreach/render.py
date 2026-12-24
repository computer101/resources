import sys, json, html, subprocess, os
sys.path.insert(0, os.path.dirname(__file__))
from content import W, SITE
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(__file__), "week1")
E = html.escape
CSS = """
*{margin:0;box-sizing:border-box}
body{width:%(w)dpx;height:%(h)dpx;background:#121418;color:#f4f1ea;font-family:'DM Sans',sans-serif;
 display:flex;flex-direction:column;padding:%(pad)dpx;position:relative;overflow:hidden}
.top{display:flex;justify-content:space-between;align-items:center;font-size:30px;letter-spacing:.04em;color:#a8a39a}
.brand b{color:#f4f1ea}.brand span{color:#f59f00}
.pill{border:2px solid #f59f00;color:#f59f00;border-radius:999px;padding:8px 22px;font-weight:700}
.main{flex:1;display:flex;flex-direction:column;justify-content:center;gap:36px}
.kicker{font-size:38px;font-weight:700;color:#f59f00;letter-spacing:.06em;text-transform:uppercase}
.big{font-family:'Archivo Black',sans-serif;font-size:%(big)dpx;line-height:1.05;letter-spacing:-.01em}
.sub{font-size:44px;line-height:1.35;color:#d6d1c7;white-space:pre-line}
.title{font-family:'Archivo Black';font-size:64px}
ol{list-style:none;display:flex;flex-direction:column;gap:22px}
li{display:flex;gap:28px;align-items:baseline;font-size:50px;line-height:1.2}
li .n{font-family:'Archivo Black';color:#f59f00;min-width:80px;text-align:right}
.note{font-size:30px;color:#a8a39a}
.label{font-size:56px;font-weight:700}
ul{display:flex;flex-direction:column;gap:26px;padding-left:0;list-style:none}
ul li{font-size:46px;color:#e6e1d8}ul li:before{content:"→";color:#f59f00;margin-right:22px}
.foot{font-size:30px;color:#a8a39a;display:flex;justify-content:space-between}
.bar{position:absolute;left:0;top:0;height:14px;width:100%%;background:#f59f00}
"""
def page(body, w, h, pad, big):
    return f"<html><head><style>{CSS % dict(w=w,h=h,pad=pad,big=big)}</style></head><body><div class='bar'></div>{body}</body></html>"
def top(paper, i=None, n=None):
    right = f"<span class='pill'>{paper}</span>"
    return f"<div class='top'><div class='brand'><b>GATE</b><span>/27</span> high-yield</div>{right}</div>"
def foot(i=None, n=None, swipe=True):
    left = f"{i}/{n}" if i else ""
    right = "swipe →" if swipe else SITE
    return f"<div class='foot'><span>{left}</span><span>{right}</span></div>"
def slide_html(s, paper, i, n):
    t = s["t"]
    if t == "cover":
        m = f"<div class='kicker'>{E(s['kicker'])}</div><div class='big'>{E(s['big'])}</div><div class='sub'>{E(s['sub'])}</div>"
    elif t == "list":
        items = "".join(f"<li><span class='n'>{s['start']+k}</span><span>{E(x)}</span></li>" for k, x in enumerate(s["items"]))
        note = f"<div class='note'>{E(s['note'])}</div>" if s.get("note") else ""
        m = f"<div class='title'>{E(s['title'])}</div><ol>{items}</ol>{note}"
    elif t == "detail":
        b = "".join(f"<li>{E(x)}</li>" for x in s["bullets"])
        m = f"<div class='kicker'>{E(s['title'])}</div><div class='label'>{E(s['label'])}</div><ul>{b}</ul>"
    else:  # cta
        m = ("<div class='kicker'>Free · no sign-up</div><div class='big'>Every high-yield topic, ranked.</div>"
             "<div class='sub'>EC · DA · CS · EE — with only the lecture you need for each.\n\nLink in bio. Follow for one topic a day.</div>")
    return page(f"{top(paper)}<div class='main'>{m}</div>{foot(i, n, swipe=(t!='cta'))}", 1080, 1350, 80, 96)
def frame_html(f, paper):
    m = f"<div class='big'>{E(f['big'])}</div><div class='sub'>{E(f['sub'])}</div>"
    return page(f"{top(paper)}<div class='main'>{m}</div><div class='foot'><span></span><span>{SITE}</span></div>", 1080, 1920, 90, 120)

os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    for post in W:
        d = os.path.join(OUT, post["slug"]); os.makedirs(d, exist_ok=True)
        if post["fmt"] == "carousel":
            pg = b.new_page(viewport={"width":1080,"height":1350})
            n = len(post["slides"])
            for i, s in enumerate(post["slides"], 1):
                pg.set_content(slide_html(s, post["paper"], i, n)); pg.wait_for_timeout(150)
                pg.screenshot(path=f"{d}/slide{i}.png")
            pg.close()
        else:
            pg = b.new_page(viewport={"width":1080,"height":1920})
            for i, f in enumerate(post["frames"], 1):
                pg.set_content(frame_html(f, post["paper"])); pg.wait_for_timeout(150)
                pg.screenshot(path=f"{d}/frame{i}.png")
            pg.close()
    b.close()
# Shorts: 3.2 s per frame with 0.4 s crossfades, silent, H.264 9:16
for post in W:
    if post["fmt"] != "short": continue
    d = os.path.join(OUT, post["slug"]); n = len(post["frames"]); dur, xf = 3.2, 0.4
    ins = sum([["-loop","1","-t",str(dur),"-i",f"{d}/frame{i}.png"] for i in range(1,n+1)], [])
    fc, last, off = [], "[0:v]", 0.0
    for i in range(1, n):
        off += dur - xf
        out = f"[v{i}]"; fc.append(f"{last}[{i}:v]xfade=transition=fade:duration={xf}:offset={off:.2f}{out}"); last = out
    fc.append(f"{last}format=yuv420p[vout]")
    cmd = ["ffmpeg","-y","-loglevel","error",*ins,"-f","lavfi","-t",str(off+dur),"-i","anullsrc=r=44100:cl=stereo",
           "-filter_complex",";".join(fc),"-map","[vout]","-map",f"{n}:a","-c:v","libx264","-preset","veryfast","-crf","20",
           "-r","30","-c:a","aac","-shortest","-movflags","+faststart",f"{d}/short.mp4"]
    subprocess.run(cmd, check=True)
print("done")
