"""Cover names in a capture with solid paint. Coordinates are CSS px. Needs Pillow: uv run --with pillow python my_mask.py

    from mask import Mask
    m = Mask("/path/outside/the/project/raw.png")          # 2x capture
    m.cover(34, 152, 280, 170, "Client A watch", size=13.5) # paint over, then write a stand-in
    m.bar(498, 1290, 425)                                   # a grey bar in place of a line of text
    m.save("assets/screens/watch.png")
"""
from PIL import Image,ImageDraw,ImageFont
class Mask:
    def __init__(s,path,scale=2): s.k=scale; s.i=Image.open(path).convert("RGB"); s.d=ImageDraw.Draw(s.i)
    def font(s,size,weight):
        f=ImageFont.truetype("/System/Library/Fonts/SFNS.ttf",int(size*s.k)); v=[]
        for a in f.get_variation_axes():
            n=a["name"]; n=n.decode() if isinstance(n,bytes) else n; v.append(weight if n.strip()=="Weight" else a["default"])
        f.set_variation_by_axes(v); return f
    def at(s,x,y): return s.i.getpixel((int(x*s.k),int(y*s.k)))
    def cover(s,x0,y0,x1,y1,text="",size=13,weight=500,colour="#f5f5f5",fill=None):
        k=s.k; s.d.rectangle([x0*k,y0*k,x1*k,y1*k],fill=fill or s.at(x0-2,(y0+y1)/2))
        if text: s.d.text((x0*k,(y0+y1)/2*k),text,font=s.font(size,weight),fill=colour,anchor="lm")
    def bar(s,x0,x1,y,h=14,fill="#3a3a3a"): k=s.k; s.d.rounded_rectangle([x0*k,(y-h/2)*k,x1*k,(y+h/2)*k],4*k,fill=fill)
    def save(s,path): s.i.save(path); print(path,s.i.size,"- now look at it at full size")
