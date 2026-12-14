"""Add what the conference programmes show to the SAC programme files (only this atlas has this tool).

dblp lists the papers of the proceedings only. The programme of the conference also shows keynotes,
invited talks, panels and tutorials. They are read from the programme pages of each year (one file per
year: data/programme/sac<year>.json) and added to data/programs/sac<year>.txt, which
tools/import_dblp.py has written just before.

For SAC 1988 and 1989 (Workshop on Applied Computing) dblp has nothing. Their proceedings are known
from the scanned table of contents and programme on www.sigapp.org; the whole programme file of these
years is written from data/programme/sac1988.json and sac1989.json.

data/programme/sac<year>.json:
    {"year": 1997, "source": "<address of the programme>", "read": "<date>", "note": "...",
     "sessions": [{"title": "...", "chairs": ["Name {Main Name Dblp...}", ...],
                   "items": [{"kind": "paper|keynote|invited|talk|panel", "title": "...",
                              "authors": ["Name {Main Name Dblp...}", "Name [moderator]", ...]}]}],
     "dblp": {"Dblp...": "<dblp id>", ...}}
A name in braces is joined to a dblp person (found before by name: the only SAC author with this
name, or the only dblp person with this full name, or checked by hand); a name without braces is
shown as printed. "dblp" gives the dblp id of every person in braces. "paper" is a paper of the
proceedings (used for 1988 and 1989 only); a tutorial is a talk.

How a file is written:
- a keynote, invited talk or panel that the proceedings print (and dblp lists) is moved from its
  track into the programme session, so it is not shown twice; its line keeps the title and names of
  the proceedings, and gets the people and roles that only the programme names (panelists, moderator);
- everything else of the programme is added at the end, session by session;
- a person already in the SAC atlas keeps the name the atlas uses for this dblp id;
- the dblp ids of the people in braces are added to data/people.yaml.

Run:  python3 tools/import_dblp.py ... && python3 tools/add_programme.py
"""
import difflib
import json
import re

from atlas_lib import DATA, PROGRAMS, name_key, title_key

KIND = {"paper": "", "keynote": "@keynote ", "invited": "@invited ", "talk": "@talk ", "panel": "@panel "}
OWN = "# made by tools/add_programme.py from data/programme/"
MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
BRACED = re.compile(r"\{([^{}]*) (Dblp[a-z0-9]+)\}")


def key(title):
    """title without 'Keynote address:', '(keynote address - abstract)', '(abstract only)' and the like"""
    title = re.sub(r"^\s*(keynote( address| talk)?|invited (talk|paper)|panel( session)?)\s*:\s*", "", title.split("|")[0], flags=re.I)
    return title_key(re.sub(r"\s*\([^()]*\)\s*$", "", title))


def surname(a):
    a = re.sub(r"\s*[{\[].*$", "", a).strip()
    return title_key(a.split()[-1]) if a else ""


def merge(line, people):
    """the line of the proceedings with the people of the programme: the programme's order and roles,
    the proceedings' spelling and dblp id for every person found in both"""
    title, _, printed = line.partition(" | ")
    printed = [p.strip() for p in printed.split(";") if p.strip()]
    out, used = [], set()
    for a in people:
        role = re.search(r"\s*\[[^\]]*\]$", a)
        hit = next((i for i, p in enumerate(printed) if i not in used and surname(p) == surname(a)), None)
        if hit is None:
            out.append(a)
        else:
            used.add(hit)
            out.append(printed[hit] + (role.group(0) if role else ""))
    out += [p for i, p in enumerate(printed) if i not in used]
    return f"{title} | {'; '.join(out)}"


def close(a, b):
    return a == b or (min(len(a), len(b)) > 15 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.85)


def main():
    progs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((DATA / "programme").glob("sac*.json"))]
    # the name the atlas uses for each dblp person (from the files of tools/import_dblp.py)
    shown = {}
    for p in sorted(PROGRAMS.glob("sac*.txt")):
        text = p.read_text(encoding="utf-8")
        if OWN not in text:
            for m in BRACED.finditer(text):
                shown.setdefault(m.group(2), m.group(1))

    def person(a):
        return BRACED.sub(lambda m: "{" + shown.get(m.group(2), m.group(1)) + " " + m.group(2) + "}", a)

    pid_of = {}
    for prog in progs:
        year = prog["year"]
        path = PROGRAMS / f"sac{year}.txt"
        lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
        own = not lines or any(l.startswith(OWN) for l in lines)
        if not own and any(l.startswith("# programme:") for l in lines):
            raise SystemExit(f"{path.name} has the programme already: run tools/import_dblp.py first")
        for code, pid in prog.get("dblp", {}).items():
            pid_of[code] = pid
        head = [] if own else [l for l in lines if l.startswith("#")]
        body = [] if own else [l for l in lines if l.strip() and not l.startswith("#")]
        keys = [None if l.startswith("@session") else key(l.lstrip("@").split(" ", 1)[-1] if l.startswith("@") else l)
                for l in body]
        used, out, moved, added = set(), [], 0, 0
        for s in prog["sessions"]:
            out.append(f"@session {s['title'].replace('|', '/')} | {'; '.join(person(c) for c in s['chairs'])}")
            for it in s["items"]:
                k = key(it["title"])
                hit = None
                if it["kind"] in ("keynote", "invited", "panel"):
                    hit = next((i for i, kk in enumerate(keys) if kk and i not in used and close(k, kk)), None)
                if hit is not None:
                    used.add(hit)
                    line = body[hit]
                    if not line.startswith("@"):
                        line = KIND[it["kind"]] + line   # a keynote that the proceedings print as a paper
                    line = merge(line, [person(a) for a in it["authors"]])
                    out.append(line)
                    moved += 1
                    continue
                title = it["title"].replace("|", "/").strip()
                if title[:1] in "@#":
                    title = "​" + title
                out.append(f"{KIND[it['kind']]}{title} | {'; '.join(person(a) for a in it['authors'])}")
                added += 1
        rest = [body[i] for i in range(len(body)) if i not in used]
        if own:
            head = [f"# SAC {year}", f"# source: {prog['source']} (read {prog['read']})",
                    f"{OWN}sac{year}.json",
                    "# The proceedings of this year are not in dblp (nor in Crossref or OpenAlex)."]
            if prog.get("note"):
                head.append(f"#   {prog['note']}")
        else:
            head += [f"# programme: {prog['source']} (read {prog['read']})",
                     f"#   keynotes, invited talks, panels and tutorials added by tools/add_programme.py;"
                     f" {moved} of them printed in the proceedings (moved here from their tracks),"
                     f" {added} only in the programme"]
            if prog.get("note"):
                head.append(f"#   {prog['note']}")
        path.write_text("\n".join(head + rest + out) + "\n", encoding="utf-8")
        print(f"{path.name}: {moved} moved from the proceedings, {added} added from the programme")

    # dblp ids of the people in braces
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8")
    top, _, tail = text.partition(MARK)
    ids = dict(re.findall(r"- \{id: (name:[a-z0-9-]+), dblp: \"([^\"]+)\"\}", tail))
    new = 0
    for prog in progs:
        p = PROGRAMS / f"sac{prog['year']}.txt"
        for m in BRACED.finditer(p.read_text(encoding="utf-8")):
            k = name_key(m.group(1) + " " + m.group(2))
            if k not in ids and m.group(2) in pid_of:
                ids[k] = pid_of[m.group(2)]
                new += 1
    body = [f"  - {{id: {k}, dblp: \"{ids[k]}\"}}" for k in sorted(ids)]
    path.write_text(top.rstrip() + "\n\n" + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"people.yaml: {new} dblp ids added")


if __name__ == "__main__":
    main()
