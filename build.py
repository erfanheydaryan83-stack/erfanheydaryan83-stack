"""Builds animated 'contribution square' SVG cards + README.md."""
import json, os, random, textwrap, datetime as dt, urllib.request, urllib.error
from xml.sax.saxutils import escape as e
with open("config.json", encoding="utf-8") as _f: C = json.load(_f)
W = 900
THEMES = {"dark": dict(bg="#000000", fg="#f0f0f0", dim="#8b8b8b", line="#222222", s=["#1c0606","#5c0b0b","#9e1010","#e01b1b","#ff5a4f"]),
          "light": dict(bg="#ffffff", fg="#161616", dim="#6a6a6a", line="#e4e4e4", s=["#f4e4e4","#f7b4ae","#ee6a60","#cf1f1f","#8c0d0d"])}
GLYPHS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", """7E1111117E 7F49494936 3E41414122 7F4141221C 7F49494941 7F09090901 3E4149497A 7F0808087F 00417F4100 2040413F01
7F08142241 7F40404040 7F020C027F 7F0408107F 3E4141413E 7F09090906 3E4151215E 7F09192946 4649494931 01017F0101 3F4040403F 1F2040201F 3F4038403F 6314081463 0708700807 6151494543""".split()))

def sq(x, y, size, fill): return f'<rect class="q d{random.randrange(20)}" x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="1" fill="{fill}"/>'
def tx(x, y, s, fill, size=13, extra=""): return f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" {extra}>{e(str(s))}</text>'
def head(t, title, cmd, x=0, y=0):
    return sq(x, y+8, 10, t["s"][3]) + tx(x+18, y+18, title, t["fg"], 15, 'font-weight="bold"') + tx(x+30+len(title)*9.5, y+18, cmd, t["dim"])

def svg(path, w, h, body, t):
    delays = "".join(f".d{i}{{animation-delay:{i*.07:.2f}s}}" for i in range(20))
    css = ("text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}"
           ".q{animation:b 14s infinite both}@keyframes b{0%,1%{opacity:0}4%{opacity:1}6%{opacity:.35}9%,91%{opacity:1}97%,100%{opacity:0}}"
           + delays + "@media (prefers-reduced-motion:reduce){.q{animation:none}}")
    open(path, "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><style>{css}</style><rect width="{w}" height="{h}" fill="{t["bg"]}"/>{body}</svg>')

def face(t, cols=40, rows=46, cell=6):
    out = []
    img = None
    if not os.path.exists(C["avatar"]) and os.getenv("GH_TOKEN"):
        try:
            urllib.request.urlretrieve(f'https://github.com/{os.getenv("GH_USER") or C["username"]}.png?size=460', C["avatar"])
        except OSError:
            pass  # offline / GitHub unreachable: fall back to the placeholder face
    if os.path.exists(C["avatar"]):
        try:
            from PIL import Image, ImageOps
            img = ImageOps.fit(Image.open(C["avatar"]).convert("L"), (cols, rows))
        except (ImportError, OSError, ValueError):
            img = None
    for y in range(rows):
        for x in range(cols):
            if img:
                lv = img.getpixel((x, y)) * 5 // 256
                if ((x-cols/2)/(cols*.48))**2 + ((y-rows/2)/(rows*.52))**2 > 1: lv = 0  # trim the background
            else:  # generic head-and-shoulders placeholder
                head_ = ((x-20)/10)**2 + ((y-17)/13)**2 < 1
                body = y > 31 and ((x-20)/18)**2 + ((y-48)/17)**2 < 1
                lv = (4 if x < 19 else 3 if x < 25 else 2) if head_ or body else 0
                if head_ and y < 12: lv = 1 + random.randrange(2)
            if t["bg"] == "#ffffff" and img and lv: lv = 5 - lv
            if lv: out.append(sq(10+x*cell, 12+y*cell, cell-1, t["s"][lv]))
    return "".join(out)

def hero(t):
    name = [c for c in C["name"].upper() if c in GLYPHS]
    cell = min(14, 560 // max(1, len(name)*6))
    b = face(t)
    for i, c in enumerate(name):
        for col in range(5):
            bits = int(GLYPHS[c][col*2:col*2+2], 16)
            for row in range(7):
                if bits >> row & 1: b += sq(300+(i*6+col)*cell, 80+row*cell, cell-2, t["s"][random.choice([3,3,4])])
    return 300, b + tx(300, 220, C["headline"], t["fg"], 15, 'font-weight="bold"') + sq(300, 236, 9, t["s"][3]) + tx(316, 245, C["location"], t["dim"])

def stats(t, d):
    b = head(t, "stats", "")
    keys = ["Commits","PRs","Issues","Stars","Repos"]
    top = max(d[k] for k in keys) or 1
    for i, k in enumerate(keys):
        x, n = 10+i*100, max(1, round((d[k]/top)**.5*14)) if d[k] else 0
        for r in range(n):
            for c in range(5): b += sq(x+c*11, 190-r*10, 9, t["s"][3 if r < n-1 else 4])
        b += tx(x, 180-n*10, f"{d[k]:,}", t["fg"], 16, 'font-weight="bold"') + tx(x, 218, k, t["dim"], 11)
    total = sum(d["langs"].values()) or 1
    langs = sorted(d["langs"].items(), key=lambda p: -p[1])[:5]
    shade = [4, 3, 2, 1, 0]  # brightest for the top language, dimmer for the rest
    exacts = [v*100/total for _, v in langs]
    counts = [int(x) for x in exacts]
    if sum(v for _, v in langs) == total:  # every language is shown: make the grid add up to 100
        for i in sorted(range(len(langs)), key=lambda i: -(exacts[i]-counts[i]))[:100-sum(counts)]: counts[i] += 1
    cells = [i for i, c in enumerate(counts) for _ in range(c)][:100]
    b += head(t, "Languages", "", 540, 22)
    for n in range(100):
        b += sq(540+n%10*15, 200-n//10*15, 13, t["s"][shade[cells[n]]] if n < len(cells) else t["s"][0])
    for i, (k, v) in enumerate(langs):
        y = 75+i*24
        b += sq(710, y-9, 10, t["s"][shade[i]]) + tx(726, y, k, t["fg"], 12) + tx(W, y, f"{v*100/total:.0f}%", t["dim"], 11, 'text-anchor="end"')
    return 230, b

def streak(t, d):
    today = dt.date.today().isoformat()
    days = [x for x in d["days"] if x[0] <= today]  # the calendar may pad the current week with future days
    cur = best = run = 0
    for _, n in days:
        run = run+1 if n else 0
        best = max(best, run)
    for i, (_, n) in enumerate(reversed(days)):
        if n: cur += 1
        elif i: break  # an empty "today" does not break the streak
    b = head(t, "streak", "git log --since=1.year")
    start = dt.date.fromisoformat(days[0][0])
    off = (start.weekday()+1) % 7
    for i, (_, n) in enumerate(days):
        col, row = divmod(i+off, 7)
        b += sq(30+col*13.5, 40+row*13.5, 11, t["s"][0 if not n else min(4, 1+n//3)])
    for label, row in (("Mon",1),("Wed",3),("Fri",5)): b += tx(0, 49+row*13.5, label, t["dim"], 9)
    for i, (v, label) in enumerate([(f"{sum(n for _,n in days):,}","contributions"),(f"{cur} days","current streak"),(f"{best} days","longest, past year")]):
        b += tx(W, 52+i*36, v, t["s"][3] if i == 0 else t["fg"], 17, 'text-anchor="end" font-weight="bold"') + tx(W, 66+i*36, label, t["dim"], 10, 'text-anchor="end"')
    return 150, b

def push(t, d):
    b = tx(0, 20, "$ git push origin main", t["fg"]) + tx(0, 42, f"Writing objects: 100% ({d['Commits']:,}/{d['Commits']:,}), done.", t["dim"], 12)
    for i in range(70): b += f'<rect class="q" style="animation-delay:{i*.05:.2f}s" x="{i*9}" y="54" width="7" height="10" fill="{t["s"][3]}"/>'
    return 75, b

def timeline(t, d):
    b = head(t, "timeline", "gh repo list --sort pushed")
    today = dt.date.today(); end = today.year*12+today.month-1
    for c in range(0, 24, 4):
        m = end-23+c
        b += tx(190+c*29, 42, dt.date(m//12, m%12+1, 1).strftime("%b %y"), t["dim"], 10)
    for i, r in enumerate(d["repos"][:8]):
        y = 52+i*20
        a, z = (max(0, min(23, int(r[k][:4])*12+int(r[k][5:7])-1-(end-23))) for k in ("created", "pushed"))
        b += tx(0, y+10, r["name"][:24], t["fg"], 11)
        for c in range(24):
            b += sq(190+c*29, y, 12, t["s"][(4 if c == z else 3) if a <= c <= z else 0])
    return 60+20*len(d["repos"][:8]), b

def apply_live(d):
    """Replace the manual projects with pinned GitHub repos when set to "auto"."""
    if C.get("projects_mode") == "auto" and "picks" in d:
        C["projects"] = [[r["name"], *(textwrap.wrap(r["desc"], 48, max_lines=2, placeholder="...")+["", ""])[:2], r["lang"]] for r in d["picks"][:4]]

def sample_repos(d):
    today = dt.date.today()
    d["repos"] = [{"name": p[0], "created": (today-dt.timedelta(90+i*130)).isoformat(), "pushed": (today-dt.timedelta(i*40)).isoformat()} for i, p in enumerate(C["projects"])]
    return d

def fetch():
    token = os.getenv("GH_TOKEN")
    if not token:  # offline preview with sample data
        r = random.Random(7); today = dt.date.today()
        d = dict(C["demo"]); d["days"] = [((today-dt.timedelta(364-i)).isoformat(), r.choice([0,0,1,2,3,5,8])) for i in range(365)]
        return sample_repos(d)
    q = """query($u:String!){user(login:$u){pullRequests{totalCount} issues{totalCount}
    contributionsCollection{totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}
    pinnedItems(first:4,types:REPOSITORY){nodes{... on Repository{name description primaryLanguage{name}}}}
    repositories(first:50,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){totalCount nodes{name description createdAt pushedAt stargazerCount primaryLanguage{name}
    defaultBranchRef{target{... on Commit{history(first:5){nodes{abbreviatedOid messageHeadline committedDate author{user{login}}}}}}}
    languages(first:10){edges{size node{name}}}}}}}"""
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query":q,"variables":{"u":os.getenv("GH_USER") or C["username"]}}).encode(), {"Authorization":f"bearer {token}"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=30))
    except (urllib.error.URLError, TimeoutError, ValueError) as ex:
        raise SystemExit(f"GitHub API request failed: {ex}")
    if res.get("errors"): raise SystemExit(res["errors"])
    u = (res.get("data") or {}).get("user")
    if not u: raise SystemExit(f"GitHub user not found: {os.getenv('GH_USER') or C['username']}")
    cc = u["contributionsCollection"]; repos = u["repositories"]
    langs = {}
    for n in repos["nodes"]:
        for x in n["languages"]["edges"]: langs[x["node"]["name"]] = langs.get(x["node"]["name"], 0)+x["size"]
    me = (os.getenv("GH_USER") or C["username"]).lower()
    own = [n for n in repos["nodes"] if n["name"].lower() != me]
    info = lambda n: {"name": n["name"], "desc": n["description"] or "", "lang": (n["primaryLanguage"] or {}).get("name", "")}
    commits = []
    for n in own:
        hist = ((n["defaultBranchRef"] or {}).get("target") or {}).get("history", {}).get("nodes", [])
        for c in hist:
            author = (((c.get("author") or {}).get("user")) or {}).get("login") or ""
            if author.lower() == me:
                commits.append({"oid": c["abbreviatedOid"], "msg": c["messageHeadline"], "date": c["committedDate"][:10], "repo": n["name"], "at": c["committedDate"]})
    commits.sort(key=lambda c: c["at"], reverse=True)
    picks = [info(n) for n in u["pinnedItems"]["nodes"] if n["name"].lower() != me] or [info(n) for n in own[:4]]
    return {"picks": picks, "commits": commits,
            "repos": [{"name": n["name"], "created": n["createdAt"][:10], "pushed": n["pushedAt"][:10]} for n in own if n["pushedAt"]],
            "Commits":cc["totalCommitContributions"],"PRs":u["pullRequests"]["totalCount"],"Issues":u["issues"]["totalCount"],
            "Stars":sum(n["stargazerCount"] for n in repos["nodes"]),"Repos":repos["totalCount"],"langs":langs,
            "days":[(x["date"],x["contributionCount"]) for w in cc["contributionCalendar"]["weeks"] for x in w["contributionDays"]]}

def pic(name, alt, width="100%"):
    return f'<picture><source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg"><img src="assets/{name}-dark.svg" alt="{e(alt)}" width="{width}"></picture>'

def resume_md(r):
    """Render the resume (about, skills, experience, ...) as plain Markdown."""
    md = ["## About", r["about"]]
    if r.get("skills"):
        md.append("## Skills\n\n" + "\n".join(f"- **{g}:** " + ", ".join(items) for g, items in r["skills"]))
    if r.get("experience"):
        jobs = []
        for j in r["experience"]:
            block = f"### {j['role']} · {j['org']}\n`{j['date']}`"
            if j.get("points"): block += "\n" + "\n".join(f"- {p}" for p in j["points"])
            jobs.append(block)
        md.append("## Experience\n\n" + "\n\n".join(jobs))
    if r.get("projects"):
        projects = []
        for p in r["projects"]:
            block = f"### {p['name']}\n{p['desc']}"
            if p.get("stack"): block += "\n" + " ".join(f"`{s}`" for s in p["stack"])
            projects.append(block)
        md.append("## Projects\n\n" + "\n\n".join(projects))
    if r.get("education"):
        md.append("## Education\n\n" + "\n\n".join(
            f"### {e['degree']} · {e['school']}\n`{e['date']}`" + (f"\n{e['note']}" if e.get("note") else "")
            for e in r["education"]))
    if r.get("certifications"):
        md.append("## Certifications & Activities\n\n" + "\n".join(f"- {c}" for c in r["certifications"]))
    if r.get("highlights"):
        md.append("## Highlights\n\n" + "\n".join(f"- {h}" for h in r["highlights"]))
    if r.get("contact"):
        md.append("## Contact\n\n" + " · ".join(f"[{n}]({u})" for n, u in r["contact"]))
    return "\n\n".join(md)

def main():
    os.makedirs("assets", exist_ok=True)
    d = fetch(); apply_live(d); user = os.getenv("GH_USER") or C["username"]
    for mode, t in THEMES.items():
        random.seed(42)
        cards = {"hero":hero(t),"stats":stats(t,d),"streak":streak(t,d),"timeline":timeline(t,d),"push":push(t,d)}
        for n, (h, body) in cards.items(): svg(f"assets/{n}-{mode}.svg", W, h, body, t)
        for i, (n, l1, l2, lang) in enumerate(C["projects"]):
            b = f'<rect x=".5" y=".5" width="439" height="119" rx="6" fill="none" stroke="{t["line"]}"/>' + sq(16,18,10,t["s"][3]) + tx(34,28,n,t["s"][3],15,'font-weight="bold"') + tx(16,56,l1,t["dim"],12) + tx(16,74,l2,t["dim"],12) + sq(16,95,9,t["s"][2]) + tx(32,104,lang,t["fg"],12)
            svg(f"assets/project{i}-{mode}.svg", 440, 120, b, t)
    md = [pic("hero", f'{C["name"]}: {C["headline"]}'), resume_md(C["resume"]), pic("stats","GitHub stats"), pic("streak","Contribution streak")]
    if d["repos"]: md.append(pic("timeline","Project timeline"))
    if C["projects"]:
        md.append("### Pinned repositories")
        md.append(" ".join(f'<a href="https://github.com/{user}/{p[0]}">{pic(f"project{i}", p[0], "49%")}</a>' for i, p in enumerate(C["projects"])))
    md.append(pic("push","git push origin main"))
    open("README.md","w",encoding="utf-8").write("\n\n".join(md)+"\n")

if __name__ == "__main__": main()
