#!/usr/bin/env python3
"""Hand-check aid: rescore with Markdown formatting removed ([text](url) -> text, emphasis inside words, newlines). Usage: python3 score_normalized.py data/run1"""
import json,re,glob,sys
T=json.load(open("tasks.json"))
F={p["id"]:p["facts"] for p in T["pages"]}
def norm(t):
    t=re.sub(r"!?\[([^\]]*)\]\([^)]*\)",r"\1",t)   # [text](url) -> text
    t=t.replace("\\","")
    t=re.sub(r"(?<=\w)[_*]+\s?(?=\w)","",t)         # _ser_ ializing -> serializing
    t=re.sub(r"[*_`#>|]+"," ",t)
    t=t.replace("\u2019","'")
    return re.sub(r"\s+"," ",t)
rows={}
for f in sorted(glob.glob(sys.argv[1] + "/raw/*.json")):
    d=json.load(open(f)); t=d["text"]; n=norm(t)
    for i,pat in enumerate(F[d["page"]]):
        a=bool(re.search(pat,t,re.I)); b=bool(re.search(pat,n,re.I))
        rows.setdefault((d["api"],d["variant"]),[0,0]); rows[(d["api"],d["variant"])][0]+=a; rows[(d["api"],d["variant"])][1]+=b
        if a!=b: print(f"{d['page']} {d['api']} {d['variant']} fact{i+1}: strict miss, present after markdown normalization: {pat}")
print()
for k,v in sorted(rows.items()): print(k, "strict",v[0],"normalized",v[1])
