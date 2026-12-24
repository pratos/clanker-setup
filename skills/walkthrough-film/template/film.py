"""This film's scenes. Cues are in the skill's references/cues.md. Run: python3 film.py"""
from pathlib import Path
import lines as L
from filmkit import Film
CSS=""   # this film's own look: fonts, colours, the recurring device
HOLD={}  # extra seconds after a line, for reading
film=Film(Path(__file__).resolve().parent,L.LINES,"Untitled walkthrough",colours=dict(hook="#e9dfd0",ask="#1f4b43",start="#e9dfd0"),dark={"hook","start"},
    names=dict(hook="Hook",ask="Step 1: Ask",start="How to start"),spoken=L.SPOKEN,hold=HOLD,css=CSS)
SC={}
SC["hook"]='''<h1 class="t" style="left:130px;top:360px;font-size:170px;width:1600px" data-in="start+0.1:blur">Who’s chasing this?</h1>
<p class="s" style="left:136px;top:760px;width:1400px" data-in="h1@delivery:rise">One delivery. No tracking number.</p>'''
SC["ask"]='''<div class="state" data-out="a2:up"><h1 class="t" style="left:130px;top:360px;font-size:170px;width:1600px" data-in="a1+0.1:blur">Ask one question</h1></div>
<div class="state"><div class="panel" style="left:130px;top:150px;width:1660px;height:780px" data-in="a2-0.1:big"><div class="card" data-in="a2@answer:rise">The answer</div><div class="card" data-in="a2@sources:rise">Where it came from</div></div></div>'''
SC["start"]='''<h1 class="t" style="left:130px;top:360px;font-size:170px;width:1600px" data-in="start+0.1:blur">Pick one job that slips</h1>'''
film.write(SC)
