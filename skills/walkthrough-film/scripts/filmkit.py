"""The voice-timed builder: lines + recorded takes + scene HTML -> HyperFrames compositions, index, captions, SCRIPT.md."""
import re,json,math,hashlib,struct
from pathlib import Path
IN={"pop":('opacity:0,scale:.82','opacity:1,scale:1,duration:.5,ease:"back.out(1.5)"'),
"rise":('opacity:0,y:70','opacity:1,y:0,duration:.6,ease:"expo.out"'),
"left":('opacity:0,x:-160','opacity:1,x:0,duration:.65,ease:"expo.out"'),
"right":('opacity:0,x:160','opacity:1,x:0,duration:.65,ease:"expo.out"'),
"drop":('opacity:0,y:-90','opacity:1,y:0,duration:.6,ease:"back.out(1.3)"'),
"blur":('opacity:0,filter:"blur(9px)"','opacity:1,filter:"blur(0px)",duration:.22,ease:"power2.out"'),
"wipe":('clipPath:"inset(0% 100% 0% 0%)"','clipPath:"inset(0% 0% 0% 0%)",duration:.6,ease:"power3.inOut"'),
"grow":('scaleY:0,transformOrigin:"50% 100%"','scaleY:1,duration:.55,ease:"power4.out"'),
"big":('opacity:0,y:420','opacity:1,y:0,duration:.8,ease:"expo.out"'),
"lit":('opacity:.22','opacity:1,duration:.25,ease:"power2.out"'),
"line":('scaleX:0,transformOrigin:"0% 50%"','scaleX:1,duration:.4,ease:"power3.inOut"'),
"fade0":('opacity:0','opacity:1,duration:.2')}
OUT={"fade":'opacity:0,duration:.22,ease:"power2.in"',"left":'opacity:0,x:-260,duration:.32,ease:"power3.in"',"up":'opacity:0,y:-160,duration:.32,ease:"power3.in"',
"shrink":'opacity:0,scale:.7,duration:.3,ease:"power3.in"',"dim":'opacity:.3,duration:.3,ease:"power2.out"'}
BASE='''#root{position:absolute;inset:0;overflow:hidden;background:GROUND;color:INK;font-family:"Inter",sans-serif}
#root *{box-sizing:border-box;margin:0;padding:0}.state{position:absolute;inset:0}.ch{position:absolute}
.t{position:absolute;font-weight:800;letter-spacing:-.035em;line-height:1}.s{position:absolute;font-size:52px;font-weight:500;line-height:1.25}
.panel{position:absolute;background:#151515;color:#f5f5f5;border-radius:36px;padding:56px 64px;display:flex;flex-direction:column;gap:26px}.panel>*{flex:none}
.card{background:#1d1d1d;border:2px solid rgba(255,255,255,.1);border-radius:26px;padding:32px 38px;font-size:43px;line-height:1.35}
.tag{position:absolute;left:90px;bottom:80px;font-weight:800;font-size:80px;letter-spacing:-.03em;background:#fff;color:#151515;border-radius:26px;padding:20px 44px 26px}
.shot{position:absolute;inset:0;overflow:hidden;background:#151515}.shot img{position:absolute;left:0;top:0;width:1920px;transform-origin:0 0}
.vid{position:absolute;overflow:hidden;border-radius:36px;background:#151515}.vid video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cover{position:absolute;inset:0;z-index:50}
'''
WORDS=lambda s:re.findall(r"[a-z0-9']+",s.lower())
def key(tone,text): return hashlib.sha1((tone+text).encode()).hexdigest()[:10]
class Film:
    def __init__(s,root,lines,title,colours,dark=(),names=None,spoken=None,hold=None,css="",base=BASE,fx=None,idle=True):
        """colours: scene -> ground. dark: scenes whose ground needs dark ink. names: scene -> heading in SCRIPT.md."""
        s.H=Path(root); s.lines=lines; s.title=title; s.col=colours; s.dark=set(dark); s.names=names or {}; s.spoken=spoken or {}; s.hold=hold or {}; s.css=base+css; s.fx=fx or {}; s.idle=idle
        p=s.H/"assets/vo/takes.json"; db=json.loads(p.read_text()) if p.exists() else {}
        ids=[l[0] for l in lines]; assert len(ids)==len(set(ids)),"two lines share an id"
        s.take={i:db[i] for i,_,tone,x in lines if db.get(i,{}).get("h")==key(tone,x) and (s.H/f"assets/vo/{i}.wav").exists()}
        s.txt={i:x for i,_,_,x in lines}; s.last={sc:i for i,sc,_,_ in lines}; s.T={}; s.D={}; s.S={}; t=0.0; prev=None
        s.gap,lead,s.tail=.38,.45,.45
        for i,sc,_,x in lines:
            if sc!=prev:
                assert sc not in s.S,f"scene {sc} is split in two"
                if prev: t+=s.tail-s.gap; s.S[prev][1]=t
                s.S[sc]=[t,0]; t+=lead; prev=sc
            s.D[i]=s.take[i]["dur"] if i in s.take else len(x.split())/2.95+.5
            s.T[i]=t; t+=s.D[i]+s.gap+s.hold.get(i,0)
        s.total=math.ceil((t+3.2)*30)/30; s.S[prev][1]=s.total
    def at(s,c,s0):
        m=re.match(r"(\w+?)(?:@([^+]+?))?([+-][\d.]+)?$",c); assert m,f"bad cue {c}"; i,w,o=m[1],m[2],float(m[3] or 0)
        if i=="start": return max(0,o)
        assert i in s.T,f"cue {c}: no line {i}"; v=s.T[i]-s0+o
        if w:
            x=s.txt[i].lower(); k=x.find(w.lower().replace("_"," ")); assert k>=0,f"cue {c}: not in “{s.txt[i]}”"
            v+=s.take[i]["words"][len(WORDS(x[:k]))] if "words" in s.take.get(i,{}) else s.D[i]*k/len(x)
        return round(max(0,v),3)
    def shot(s,img,stops,attrs="",scale=2):
        b=(s.H/"assets/screens"/img).read_bytes()[:24]; assert b[1:4]==b"PNG",f"{img} is not a PNG"; w,h=struct.unpack(">II",b[16:24])
        return f'<div class="shot" {attrs}><img src="assets/screens/{img}" data-cam=\'{json.dumps([w/scale,h/scale,stops])}\'></div>'
    def scene(s,sc,html,prev,q):
        s0,s1=s.S[sc]; dur=s1-s0; tw=[]; n=[0]; at=lambda c:s.at(c,s0)
        for i in s.T: html=html.replace("{"+i+"}",str(round(s.T[i]-s0-.1,3))).replace("{"+i+"d}",str(round(s.D[i]+s.gap+s.hold.get(i,0)+(s.tail if s.last[sc]==i else .25),3)))
        names="|".join(["in","out","fall","spin","cam",*s.fx])
        def el(m):
            tag=m[0]; head=s.idle and 'class="ch"' in tag
            if not head and not re.search(rf"data-({names})=",tag): return tag
            mid=re.search(r'\bid="([^"]+)"',tag)
            if mid: e=f"{sc}-{mid[1]}"; tag=tag.replace(mid[0],f'id="{e}"')
            else: n[0]+=1; e=f"{sc}-e{n[0]}"; tag=re.sub(r"^<(\w+)",rf'<\1 id="{e}"',tag)
            def g(a):
                nonlocal tag
                r=re.search(rf"""\sdata-{a}=("([^"]*)"|'([^']*)')""",tag)
                if r: tag=tag.replace(r[0],"")
                return r and (r[2] if r[2] is not None else r[3])
            if head:
                z=.9+(n[0]*.37)%1.3; a=3.5 if n[0]%2 else -3.5
                while z<dur-1.2: tw.append(f'tl.to("#{e}",{{keyframes:[{{rotation:{a},duration:.38,ease:"power2.out"}},{{rotation:{a},duration:.55}},{{rotation:0,duration:.45,ease:"power2.inOut"}}],transformOrigin:"50% 90%"}},{z:.2f});'); z+=2.3; a=-a
            if v:=g("in"): c,f=v.rsplit(":",1); tw.append(f'tl.fromTo("#{e}",{{{IN[f][0]}}},{{{IN[f][1]}}},{at(c)});')
            if v:=g("out"): c,f=v.rsplit(":",1); tw.append(f'tl.to("#{e}",{{{OUT[f]}}},{round(max(0,at(c)-.22),3)});')
            r=g("r")
            if v:=g("fall"): tw.append(f'tl.to("#{e}",{{y:1100,rotation:{r or 0},duration:.8,ease:"power2.in"}},{at(v)});')
            if v:=g("spin"): tw.append(f'tl.fromTo("#{e}",{{rotation:0}},{{rotation:720,duration:3.4,ease:"none"}},{at(v)});')
            if v:=g("cam"):
                w,h,stops=json.loads(v); p=1920/w
                for j,(c,x,y,vw) in enumerate(stops):
                    k=w/vw; X=-x*p*k; Y=min(0,max(-y*p*k,1080-h*p*k)); to=f'scale:{k:.4f},x:{X:.1f},y:{Y:.1f}'
                    tw.append(f'tl.set("#{e}",{{{to}}},0);' if j==0 else f'tl.to("#{e}",{{{to},duration:.85,ease:"power2.inOut"}},{at(c)});')
            for a,fn in s.fx.items():
                if v:=g(a): tw.extend(fn(e,v,at))
            return tag
        html=re.sub(r"<[a-z]\w*\b[^>]*>",el,html)
        if prev:
            html+=f'<div class="cover" id="{sc}-cover" style="background:{s.col[prev]}"></div>'; mv=['yPercent:-101','xPercent:-101','yPercent:101','xPercent:101'][q%4]
            tw.append(f'tl.fromTo("#{sc}-cover",{{xPercent:0,yPercent:0}},{{{mv},duration:.5,ease:"power3.inOut"}},0);')
        css=s.css.replace("GROUND",s.col[sc]).replace("INK","#151515" if sc in s.dark else "#ffffff")
        (s.H/f"compositions/{sc}.html").write_text(f'<template>\n<style>{css}</style>\n<div id="root" data-composition-id="{sc}" data-width="1920" data-height="1080" data-layout-allow-overflow>{html}</div>\n<script>\nconst tl=gsap.timeline({{paused:true}});\n'+"\n".join(tw)+f'\nwindow.__timelines["{sc}"]=tl;\n</script>\n</template>\n')
    def say(s,x):
        for a,b in s.spoken.items(): x=x.replace(a,b)
        return x
    def write(s,scenes):
        assert set(scenes)==set(s.S),f"scenes and lines differ: {set(scenes)^set(s.S)}"
        (s.H/"compositions").mkdir(exist_ok=True); order=list(s.S)
        for q,sc in enumerate(order): s.scene(sc,scenes[sc],order[q-1] if q else None,q)
        hosts="\n".join(f'<div id="{c}" class="clip slot" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{a:.3f}" data-duration="{b-a:.3f}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for c,(a,b) in s.S.items())
        aud="\n".join(f'<audio id="vo-{i}" src="assets/vo/{i}.wav" data-start="{s.T[i]:.3f}" data-duration="{s.D[i]:.3f}" data-track-index="2" data-volume="1"></audio>' for i in s.T if i in s.take)
        (s.H/"index.html").write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><title>{s.title}</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:100%;height:100%;overflow:hidden;background:{s.col[order[0]]}}}#main{{position:relative;width:100%;height:100%;overflow:hidden}}.slot{{position:absolute;inset:0;overflow:hidden}}</style></head>
<body><div id="main" data-composition-id="film" data-start="0" data-width="1920" data-height="1080" data-fps="30" data-duration="{s.total:.3f}">
{hosts}
{aud}
</div><script>window.__timelines=window.__timelines||{{}};window.__timelines["film"]=gsap.timeline({{paused:true}});</script></body></html>''')
        ts=lambda v:f"{int(v//3600):02}:{int(v//60)%60:02}:{int(v)%60:02},{int(v*1000)%1000:03}"; mm=lambda v:f"{int(v//60)}:{int(v%60):02}"
        (s.H/"captions.srt").write_text("\n".join(f"{k+1}\n{ts(s.T[i])} --> {ts(s.T[i]+s.D[i])}\n{s.say(s.txt[i])}\n" for k,i in enumerate(s.T)))
        (s.H/"timing.json").write_text(json.dumps(dict(total=s.total,scenes=s.S,lines={i:[round(s.T[i],2),round(s.D[i],2)] for i in s.T}),indent=1))
        o=[f"# {s.title}\n\nLength {mm(s.total)}\n"]; prev=None
        for i,sc,tone,x in s.lines:
            if sc!=prev: o.append(f"\n## {mm(s.S[sc][0])} {s.names.get(sc,sc.title())}\n"); prev=sc
            o.append(f"**{mm(s.T[i])}** ({tone}) {s.say(x)}\n")
        extra=s.H/"playbook.md"; (s.H/"SCRIPT.md").write_text("\n".join(o)+("\n"+extra.read_text() if extra.exists() else ""))
        miss=[i for i in s.T if i not in s.take]; print(f"{s.total:.1f}s",{c:round(a,1) for c,(a,_) in s.S.items()}); 
        if miss: print(f"{len(miss)} of {len(s.T)} lines have no current recording; their timing is estimated:"," ".join(miss))
