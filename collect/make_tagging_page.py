"""Build a local page for tagging how much English each Hindi turn contains.

Order is shuffled with a fixed seed, so the first N tagged turns are a fair sample.
No transcripts or model scores are shown, to keep the tags independent.
"""
import json
import random
from pathlib import Path

import pandas as pd

OUT = Path("data/tagging")

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Tag the Hindi turns</title><style>
body{font:17px/1.5 system-ui;max-width:680px;margin:32px auto;padding:0 16px;background:#fff;color:#1c1c1c}
audio{width:100%;margin:16px 0}button{font:inherit;padding:10px 14px;margin:4px 0;border:1px solid #888;border-radius:8px;background:#f5f5f5;color:#1c1c1c;cursor:pointer}
.t{display:block;width:100%;text-align:left}.t.on{background:#1b5e9e;color:#fff;border-color:#1b5e9e}progress{width:100%;height:10px}
kbd{border:1px solid #888;border-radius:4px;padding:0 6px;margin-right:8px}small{color:#555}</style>
<h1>How much English is in this turn?</h1>
<p>Count the English words the <b>speaker</b> says. Skip names of people and places. Count everyday words like "table" or "booking" as English.</p>
<progress id="p" max="1"></progress><p id="n"></p><audio id="a" controls></audio><div id="b"></div>
<p><button id="back">&larr; Back</button> <button id="skip">Next untagged</button> <button id="save">Download tags</button> <button id="load">Load tags</button><input id="f" type="file" accept=".csv" hidden></p>
<p><small>Keys 1-5 tag and move on. Space replays, left arrow goes back. Tags are kept in this browser; download them when you stop.</small></p>
<script>
const ids=__IDS__,T=[["none","No English words"],["few","1 or 2 English words"],["mixed","3 or more English words, still mainly Hindi"],["english","Mostly or fully English"],["unclear","Can't tell, or not Hindi/English"]];
const K="hinglish-tags-v1",$=x=>document.getElementById(x);let tags=JSON.parse(localStorage.getItem(K)||"{}"),i=0;
const next=()=>{const k=ids.findIndex(x=>!tags[x]);return k<0?ids.length-1:k};
function show(play){const id=ids[i],d=Object.keys(tags).length;$("a").src="audio/"+id+".wav";if(play)$("a").play().catch(()=>{});
$("p").value=d/ids.length;$("n").textContent=`Turn ${i+1} of ${ids.length}. ${d} tagged.`;$("b").innerHTML="";
T.forEach(([v,l],k)=>{const b=document.createElement("button");b.className="t"+(tags[id]===v?" on":"");b.innerHTML=`<kbd>${k+1}</kbd>${l}`;b.onclick=()=>tag(k);$("b").append(b)})}
function tag(k){tags[ids[i]]=T[k][0];localStorage.setItem(K,JSON.stringify(tags));if(i<ids.length-1)i++;show(true)}
$("back").onclick=()=>{if(i)i--;show(true)};$("skip").onclick=()=>{i=next();show(true)};
$("save").onclick=()=>{const l=document.createElement("a");l.href=URL.createObjectURL(new Blob(["id,tag\\n"+ids.filter(x=>tags[x]).map(x=>x+","+tags[x]).join("\\n")+"\\n"],{type:"text/csv"}));l.download="tags.csv";l.click()};
$("load").onclick=()=>$("f").click();
$("f").onchange=async e=>{const ok=new Set(T.map(t=>t[0])),known=new Set(ids);let n=0;for(const l of (await e.target.files[0].text()).split(/\\r?\\n/).slice(1)){const [id,v]=l.split(",");if(known.has(id)&&ok.has(v)&&!tags[id]){tags[id]=v;n++}}
localStorage.setItem(K,JSON.stringify(tags));e.target.value="";i=next();show(false);$("n").textContent+=` Loaded ${n} tags.`};
onkeydown=e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;if(e.key>="1"&&e.key<="5"){e.preventDefault();tag(+e.key-1)}else if(e.key===" "){e.preventDefault();$("a").currentTime=0;$("a").play()}else if(e.key==="ArrowLeft"){e.preventDefault();$("back").click()}};
i=next();show(false);
</script></html>"""

if __name__ == "__main__":
    d = pd.read_parquet("data/validation-00000-of-00001.parquet", columns=["id", "audio"])
    (OUT / "audio").mkdir(parents=True, exist_ok=True)
    for row in d.itertuples():
        (OUT / "audio" / f"{row.id}.wav").write_bytes(row.audio["bytes"])
    ids = sorted(d["id"])
    random.Random(2026).shuffle(ids)
    (OUT / "index.html").write_text(PAGE.replace("__IDS__", json.dumps(ids)), encoding="utf8")
    print(len(ids), "turns ->", (OUT / "index.html").resolve())
