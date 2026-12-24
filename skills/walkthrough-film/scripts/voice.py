"""Record lines.py in one Caramel-2 voice, score each take with Whisper, keep the best, and store word times.
Run with Caramel's own Python. Reruns only record lines whose text or tone changed."""
import sys,re,json,difflib,os,subprocess as sp
from pathlib import Path
C=Path(os.environ.get("CARAMEL",Path.home()/"personal/nyi/caramel-2")); sys.path.insert(0,str(C))
import lines as L
from filmkit import WORDS,key
H=Path(__file__).resolve().parent; V=H/"assets/vo"; V.mkdir(parents=True,exist_ok=True); DB=V/"takes.json"
db=json.loads(DB.read_text()) if DB.exists() else {}
M=os.environ.get("WHISPER_MODEL",str(Path.home()/".cache/hyperframes/whisper/models/ggml-small.en.bin"))
VOICE=getattr(L,"VOICE","caramel-2-female"); HEARD=getattr(L,"HEARD",[]); t16,js=V/"_16.wav",V/"_w"
def norm(x):
    x=x.lower()
    for a,b in HEARD: x=re.sub(a,b,x)
    return WORDS(x.replace("-"," "))
def hear(p):
    """What Whisper heard, and [(word, start seconds)]."""
    sp.run(["ffmpeg","-v","error","-y","-i",str(p),"-ar","16000",str(t16)],check=True)
    sp.run(["whisper-cli","-m",M,"-f",str(t16),"-ml","1","-sow","-oj","-of",str(js)],check=True,capture_output=True)
    seg=json.loads(Path(f"{js}.json").read_text())["transcription"]
    return " ".join("".join(x["text"] for x in seg).split()),[(w,x["offsets"]["from"]/1000) for x in seg for w in WORDS(x["text"])]
def times(text,heard):
    a=WORDS(text); st=[None]*len(a); last=0
    for i,j,n in difflib.SequenceMatcher(None,a,[w for w,_ in heard],autojunk=False).get_matching_blocks():
        for k in range(n): st[i+k]=heard[j+k][1]
    for i,x in enumerate(st): st[i]=last=x if x is not None else last
    return st
e=None
for id,_,tone,text in L.LINES:
    h=key(tone,text)
    if db.get(id,{}).get("h")==h and "words" in db[id] and (V/f"{id}.wav").exists(): continue
    if e is None:
        from caramel import CaramelEngine
        e=CaramelEngine()
    best=None
    for k in range(4):
        p=V/f"_{id}_{k}.wav"; _,d,_=e.generate(text,voice=VOICE,style=tone,seed=697+k*31,output=p)
        said,hw=hear(p); wps=len(norm(text))/d
        s=difflib.SequenceMatcher(None,norm(text),norm(said),autojunk=False).ratio()-max(0,wps-3.6)*.06  # a rushed take loses to a calm one
        if best is None or s>best[0]+.005: best=(s,p,d,said,wps,hw)
        if s>=.985: break
    best[1].replace(V/f"{id}.wav"); [q.unlink() for q in V.glob(f"_{id}_*.wav")]
    db[id]=dict(h=h,score=round(best[0],3),dur=best[2],said=best[3],words=times(text,best[5])); DB.write_text(json.dumps(db,indent=1))
    print(id,round(best[0],3),f"{best[2]:.1f}s {best[4]:.1f}w/s","" if best[0]>=.985 else "LISTEN: "+best[3],flush=True)
t16.unlink(missing_ok=True); Path(f"{js}.json").unlink(missing_ok=True)
print("voice done",round(sum(db[l[0]]["dur"] for l in L.LINES),1),"s")
