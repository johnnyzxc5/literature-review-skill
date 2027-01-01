"""Draw who cites whom among the included studies, by year and by line of work. One HTML file that opens without internet.

python citation_map.py my-review
Uses the relations collected by snowball.py. Lines of work are groups that cite each other more than the rest; the grouping is automatic, so read before naming.
To name them, write citations/lines.json as {"record id of any study in the line": "name"} and run it again. Studies not tracked yet show no references: run snowball.py --only references for them.
"""
import argparse, csv, json, textwrap
from collections import Counter, defaultdict
from html import escape
from common import load, load_jsonl, log, read_csv, review, save, versions


def groups(nodes, edges):
    """Louvain communities, always in the same order, so that two runs give the same result."""
    G = {n: defaultdict(float) for n in nodes}
    for a, b in edges: G[a][b] += 1; G[b][a] += 1
    part = {n: n for n in nodes}
    while True:
        m2 = sum(sum(v.values()) for v in G.values())
        if not m2: break
        k = {n: sum(G[n].values()) for n in G}; com = {n: n for n in G}; tot = dict(k); moved = False
        for _ in range(50):
            again = False
            for n in sorted(G):
                w = Counter()
                for q, x in G[n].items():
                    if q != n: w[com[q]] += x
                old = com[n]; tot[old] -= k[n]; best = max(sorted(w), key=lambda c: w[c] - k[n] * tot[c] / m2, default=old)
                if w[best] - k[n] * tot[best] / m2 <= w[old] - k[n] * tot[old] / m2 + 1e-12: best = old
                com[n] = best; tot[best] += k[n]; again |= best != old
            moved |= again
            if not again: break
        if not moved: break
        part = {n: com[c] for n, c in part.items()}; H = {c: defaultdict(float) for c in set(com.values())}
        for n in G:
            for q, x in G[n].items(): H[com[n]][com[q]] += x
        G = H
    out = defaultdict(list)
    for n, c in part.items(): out[c].append(n)
    return sorted((sorted(v) for v in out.values()), key=lambda v: (-len(v), v[0]))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("folder"); a.add_argument("--smallest", type=int, default=4, help="groups under this size go to 'Other'")
    o = a.parse_args(); f, cfg = review(o.folder); C = f / "citations"; R = {r["id"]: r for r in load_jsonl(f / "records/records.jsonl")}
    if not (C / "relations.csv").exists(): raise SystemExit("There are no relations yet. Run snowball.py first.")
    last = {r["id"]: r["decision"] for r in read_csv(f / "decisions.csv") if r["stage"] == "reading"}; V = versions(f); N = sorted({V.get(i, i) for i, d in last.items() if d == "include"}); ids = load(C / "ids.json"); tracked = load(C / "tracked.json"); W = {}
    for i in N + sorted(v for v in V if V[v] in N):          # a study and its other versions are one point
        for w in [*ids.get(i, []), *([R[i]["openalex"]] if R[i].get("openalex") else [])]: W.setdefault(w, V.get(i, i))
    refs, E, odd = defaultdict(set), set(), []
    for x in read_csv(C / "relations.csv"):
        p, q = W.get(x["from"]), W.get(x["to"])
        if p: refs[p].add(x["to"])
        if p and q and p != q: E.add((p, q))
    for p, q in E:
        if R[p]["year"] and R[q]["year"] and R[p]["year"] < R[q]["year"] - 1: odd.append(f"{p} ({R[p]['year']}) cites {q} ({R[q]['year']})")
    cited = Counter(q for _, q in E); L = groups(N, sorted(E)); big = [g for g in L if len(g) >= o.smallest]; rest = sorted(i for g in L if len(g) < o.smallest for i in g); names = load(C / "lines.json") if (C / "lines.json").exists() else {}; lines = []
    for k, g in enumerate(big, 1):
        top = max(g, key=lambda i: (cited[i], -(R[i]["year"] or 9999))); lines.append({"name": next((names[i] for i in g if i in names), f"Line {k}, around: {textwrap.shorten(R[top]['title'], 75, placeholder='...')}"), "ids": g})
    if rest: lines.append({"name": "Other", "ids": rest})
    where = {i: k for k, g in enumerate(lines) for i in g["ids"]}; main_ref = {}
    for i in N:
        Q = [q for p, q in E if p == i]
        if Q: main_ref[i] = max(Q, key=lambda q: (len(refs[i] & refs[q]), cited[q], q))
    nodes = [{"i": i, "t": R[i]["title"], "a": (R[i]["authors"] or "").split(";")[0], "y": R[i]["year"], "d": R[i]["doi"], "l": where[i], "c": cited[i], "m": main_ref.get(i), "u": not any("references" in tracked.get(j, {}) for j in [i] + [v for v in V if V[v] == i])} for i in N]
    save(C / "map.json", {"lines": lines, "links": sorted(E), "main_reference": main_ref, "suspicious_dates": odd}); data = json.dumps({"n": nodes, "e": sorted(E), "l": [g["name"] for g in lines]}, ensure_ascii=False).replace("</", "<\\/")
    page = """<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Citation map</title><style>
:root{--b:#fff;--t:#1c2430;--s:#5b6675;--g:#d9dee6;--c:#257de0;--o:#f47230}@media(prefers-color-scheme:dark){:root{--b:#15191f;--t:#e8ecf2;--s:#a0abba;--g:#333c48;--c:#338ced;--o:#e76624}}
body{margin:0 auto;max-width:1240px;padding:20px;background:var(--b);color:var(--t);font:15px/1.45 system-ui,sans-serif}h1{font-size:22px;font-weight:500;margin:0 0 4px}p{color:var(--s);margin:4px 0 12px;max-width:75ch}input{font:inherit;padding:7px 10px;width:min(420px,90%);border:1px solid var(--g);border-radius:6px;background:var(--b);color:var(--t)}
#w{overflow-x:auto}svg{display:block;min-width:820px;width:100%}text{fill:var(--t);font-size:12px}.y{fill:var(--s)}.k{stroke:var(--g);stroke-width:1}.e{stroke:var(--s);stroke-opacity:.18;fill:none}.e.on{stroke:var(--o);stroke-opacity:1;stroke-width:1.8}circle{fill:var(--c);stroke:var(--b);stroke-width:1.5;cursor:pointer}circle.off{opacity:.12}circle.sel{fill:var(--o)}circle:focus{outline:2px solid var(--o)}#d{min-height:92px;margin:10px 0;padding:10px 12px;border:1px solid var(--g);border-radius:6px}a{color:var(--c)}table{border-collapse:collapse;width:100%}td,th{padding:5px 8px;border-bottom:1px solid var(--g);text-align:left;vertical-align:top;font-weight:400}th{color:var(--s)}</style>
<h1>__T__</h1><p>Each point is an included study; the bigger, the more included studies cite it. A row is a line of work: studies that cite each other more than the rest. Click a point to see what it cites and who cites it. The curves join each study with the earlier one it shares most references with.</p><input id="q" type="search" placeholder="Search title, author or id" aria-label="Search"><div id="d" aria-live="polite">Click a study.</div><div id="w"></div><details><summary>All studies as a table</summary><table id="t"></table></details><script>
const D=__D__,X=new Map(D.n.map(n=>[n.i,n])),Y=D.n.map(n=>n.y).filter(Boolean),y0=Math.min(...Y),y1=Math.max(...Y),V=1200,M=250,esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const px=y=>M+20+(V-M-50)*((y||y0)-y0)/Math.max(1,y1-y0),out=new Map(),inn=new Map();D.e.forEach(([a,b])=>{(out.get(a)||out.set(a,[]).get(a)).push(b);(inn.get(b)||inn.set(b,[]).get(b)).push(a)});let yy=30,S="";const gap=(V-M-50)/Math.max(1,y1-y0),per=Math.max(1,Math.floor(gap/13));
D.l.forEach((name,k)=>{const g=D.n.filter(n=>n.l===k),by={};g.forEach(n=>(by[n.y]??=[]).push(n));let r=1;Object.values(by).forEach(v=>{v.sort((a,b)=>b.c-a.c);v.forEach((n,j)=>{n.px=px(n.y)+(j%per)*13;n.py=yy+16+Math.floor(j/per)*15});r=Math.max(r,Math.ceil(v.length/per))});const h=Math.max(52,r*15+18),w=(name+" ("+g.length+")").split(" "),L=[""];w.forEach(x=>{(L.at(-1)+" "+x).length>34?L.push(x):L[L.length-1]=(L.at(-1)+" "+x).trim()});S+=`<line class="k" x1="0" x2="${V}" y1="${yy}" y2="${yy}"/>`+L.slice(0,4).map((t,j)=>`<text x="4" y="${yy+18+j*15}">${esc(t)}</text>`).join("");yy+=Math.max(h,L.slice(0,4).length*15+12)});
let A="";for(let y=y0;y<=y1;y+=Math.max(1,Math.ceil((y1-y0)/14)))A+=`<text class="y" x="${px(y)}" y="18" text-anchor="middle">${y}</text><line class="k" x1="${px(y)}" x2="${px(y)}" y1="24" y2="${yy}"/>`;const arc=(a,b,c)=>`<path class="e ${c||""}" d="M${a.px} ${a.py}Q${(a.px+b.px)/2} ${(a.py+b.py)/2-18} ${b.px} ${b.py}"/>`;
document.getElementById("w").innerHTML=`<svg viewBox="0 0 ${V} ${yy+10}" role="img" aria-label="Studies by year and line of work">${A}${S}<g>${D.n.filter(n=>n.m).map(n=>arc(n,X.get(n.m))).join("")}</g><g id="h"></g>${D.n.map(n=>`<circle tabindex="0" data-i="${n.i}" cx="${n.px}" cy="${n.py}" r="${Math.min(9,4+Math.sqrt(n.c))}"><title>${esc(n.a)} ${n.y||""}: ${esc(n.t)}</title></circle>`).join("")}</svg>`;
const P=[...document.querySelectorAll("circle")],li=v=>(v||[]).map(i=>X.get(i)).sort((a,b)=>a.y-b.y).map(n=>`<a href="#" data-i="${n.i}">${esc(n.a)} ${n.y||""}</a>`).join(", ")||"none";function show(i){const n=X.get(i);P.forEach(c=>{const q=c.dataset.i;c.classList.toggle("sel",q===i);c.classList.toggle("off",q!==i&&!(out.get(i)||[]).includes(q)&&!(inn.get(i)||[]).includes(q))});document.getElementById("h").innerHTML=[...(out.get(i)||[]),...(inn.get(i)||[])].map(q=>arc(n,X.get(q),"on")).join("");document.getElementById("d").innerHTML=`<b style="font-weight:500">${esc(n.t)}</b><br>${esc(n.a)}, ${n.y||"no year"} · ${n.i}${n.d?` · <a href="https://doi.org/${esc(n.d)}">${esc(n.d)}</a>`:""}<br>Cites: ${n.u?"not collected yet":li(out.get(i))}<br>Cited by: ${li(inn.get(i))}`}
document.addEventListener("click",e=>{const i=e.target.dataset?.i;if(i){e.preventDefault();show(i)}});document.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.dataset?.i)show(e.target.dataset.i)});document.getElementById("q").oninput=e=>{const q=e.target.value.toLowerCase().trim();document.getElementById("h").innerHTML="";P.forEach(c=>{const n=X.get(c.dataset.i),ok=!q||(n.t+" "+n.a+" "+n.i).toLowerCase().includes(q);c.classList.toggle("off",!ok);c.classList.toggle("sel",!!q&&ok)})};
document.getElementById("t").innerHTML="<tr><th>Year</th><th>Study</th><th>Line</th><th>Cited by</th></tr>"+[...D.n].sort((a,b)=>a.l-b.l||a.y-b.y).map(n=>`<tr><td>${n.y||""}</td><td><a href="#" data-i="${n.i}">${esc(n.t)}</a><br>${esc(n.a)}</td><td>${esc(D.l[n.l])}</td><td>${n.c}</td></tr>`).join("");</script></html>"""
    (C / "map.html").write_text(page.replace("__T__", escape("Citation map: " + cfg["title"])).replace("__D__", data), encoding="utf-8", newline="\n"); alone = [i for i in N if not cited[i] and i not in main_ref]; missing = [i for i in N if "references" not in tracked.get(i, {})]
    print(f"{len(N)} studies, {len(E)} links, {len(big)} lines of work. Without links: {len(alone)}. References not collected yet: {len(missing)}.")
    if odd: print("Check these dates: " + "; ".join(odd[:10]))
    log(f, f"Citation map: {len(N)} studies, {len(E)} links, {len(big)} lines."); print(f"Open {C / 'map.html'}")
