"""verify.py FILM.mp4: check the rendered file itself. Exits 1 on a failure. It can't read names inside pictures."""
import sys,re,json,difflib,os,tempfile,subprocess as sp
from pathlib import Path
import lines as L
from filmkit import WORDS
H=Path(__file__).resolve().parent; V=sys.argv[1]; T=json.loads((H/"timing.json").read_text()); bad=[]
run=lambda *a:sp.run(a,capture_output=True,text=True)
p=json.loads(run("ffprobe","-v","error","-show_entries","stream=codec_type,width,height:format=duration","-of","json",V).stdout)
d=float(p["format"]["duration"]); kinds={x["codec_type"]:x for x in p["streams"]}; print(f"length {d:.1f}s, timeline {T['total']:.1f}s,",*(f"{x.get('width')}x{x.get('height')}" for x in [kinds.get("video",{})]))
if abs(d-T["total"])>.2: bad.append("the film is older or shorter than the current timeline; render again")
if "audio" not in kinds: bad.append("no audio")
else:
    r=run("ffmpeg","-hide_banner","-i",V,"-af","ebur128=peak=true","-f","null","-").stderr.split("Summary:")[-1]; lu=float(re.search(r"I:\s+(\S+) LUFS",r)[1]); pk=float(re.search(r"Peak:\s+(\S+) dBFS",r)[1]); print(f"loudness {lu} LUFS, peak {pk} dBFS")
    if not -18<=lu<=-11 or pk>-.5: bad.append("loudness or peak is out of range")
    with tempfile.TemporaryDirectory() as t:
        run("ffmpeg","-v","error","-i",V,"-ar","16000","-ac","1",f"{t}/a.wav"); M=os.environ.get("WHISPER_MODEL",str(Path.home()/".cache/hyperframes/whisper/models/ggml-small.en.bin"))
        heard=""; cuts=[x[0] for x in T["scenes"].values()]+[d]   # scene by scene: one long pass can drop ten seconds of clear speech
        for k,(a0,a1) in enumerate(zip(cuts,cuts[1:])):
            run("ffmpeg","-v","error","-y","-ss",f"{max(0,a0-.3):.2f}","-t",f"{a1-a0+.3:.2f}","-i",f"{t}/a.wav",f"{t}/s{k}.wav"); heard+=" "+run("whisper-cli","-m",M,"-f",f"{t}/s{k}.wav","-nt").stdout
    def norm(x):
        x=x.lower()
        for a,b in getattr(L,"HEARD",[]): x=re.sub(a,b,x)
        return WORDS(x.replace("-"," "))
    a,b=norm(" ".join(l[3] for l in L.LINES)),norm(heard); m=difflib.SequenceMatcher(None,a,b,autojunk=False); print(f"voice matches script {m.ratio():.3f}")
    for k,i,j,x,y in m.get_opcodes():
        if k!="equal": print("  script:"," ".join(a[i:j]) or "-","| heard:"," ".join(b[x:y]) or "-")
    if m.ratio()<.96: bad.append("the voice and script differ")
N=H/"never.txt"; never=[x.strip() for x in N.read_text().splitlines() if x.strip()] if N.exists() else []
files=[*(H/"compositions").glob("*.html"),*(H/x for x in("index.html","captions.srt","SCRIPT.md"))]
for f in files:
    x=re.sub(r"\s+"," ",f.read_text()).lower()
    bad+= [f"a never-show word (never.txt line {i+1}) is in {f.name}" for i,w in enumerate(never) if re.search(rf"(?<!\w){re.escape(w.lower())}(?!\w)",x)]
print(f"{len(never)} never-show words checked in {len(files)} text files" if never else "never.txt is empty: no privacy words were checked")
O=H/".hyperframes/cuts"; O.mkdir(parents=True,exist_ok=True); [q.unlink() for q in O.glob("*.png")]; n=0
for s,(a,_) in list(T["scenes"].items())[1:]:
    for o in(-.2,.15,.45,1.0): run("ffmpeg","-nostdin","-v","error","-ss",f"{a+o:.2f}","-i",V,"-frames:v","1","-vf","scale=560:-1",str(O/f"{n:03}.png")); n+=1
if n: run("ffmpeg","-v","error","-framerate","1","-i",str(O/"%03d.png"),"-vf",f"tile=4x{n//4}:padding=6:color=red",str(O/"sheet.png")); print("look at every cut:",O/"sheet.png")
print(*(f"FAIL {x}" for x in bad) if bad else ["all checks passed"],sep="\n"); sys.exit(bool(bad))
