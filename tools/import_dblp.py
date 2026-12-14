"""Write the programme files of the SAC atlas from dblp (and the few fill-ins dblp lacks).

SAC (the ACM/SIGAPP Symposium on Applied Computing) has up to five hundred papers a year, in some forty
*tracks* (topic sections, each with its own chairs). The papers are not copied by hand: they come from
dblp, which lists every paper of the proceedings with its authors and gives every author a *dblp person id*
("pid"). Two people with the same name have different pids (dblp prints them "Gang Li 0015",
"Gang Li 0001"), so the pid tells people apart better than the name.

Input files (all made once from open sources; they are not kept in this repository):
  dblp tsv      one line per dblp record of conf/sac/ (https://dblp.org/db/conf/sac/), TAB-separated:
                year, dblp key, dblp type, title, authors, pages, doi, crossref
                where authors are "Name#pid" joined by ";". Made from the dblp XML dump (https://dblp.org/xml/).
  sections tsv  dblp key, the heading of the dblp table of contents the record stands under
                (the track: "Software engineering", "Software engineering: poster papers", ...).
                Read on the dblp pages https://dblp.org/db/conf/sac/sac<year>.html.
  chairs tsv    year, track heading, chairs ("Name#pid" joined by ";"): the "Session details" records of the
                ACM proceedings in Crossref (https://api.crossref.org/), which name the chairs of each track
                (2009 and later; before, the chairs wrote a track message that dblp lists, see TRACK_MESSAGE).
  extra tsv     rows like the dblp tsv for papers of the proceedings that dblp lacks (key "doi:<doi>");
                SAC 1990 and 1991 (IEEE proceedings, not in dblp) come from Crossref this way.
                An author may have no dblp id ("Name#"): such a person is written by name only.

Run:  python3 tools/import_dblp.py --dblp dblp-sac-all.tsv --sections sections.tsv --chairs chairs.tsv \
          --extra extra-sac.tsv
It writes data/programs/sac<year>.txt and the dblp ids of all people at the end of data/people.yaml
(after the line "# dblp ids, written by tools/import_dblp.py").

How a person is written in a programme file: "Gang Li {Gang Li Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Gang Li").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.

A track becomes a session ("@session <track> | <chairs>"). A paper in a track part named
"poster papers" or "posters" is a poster (the shared rule POSTER_SESSION), and so is a
"Student research abstract" (the posters of the Student Research Competition). The short messages
of the track chairs (front matter) are not papers: their authors become the chairs of the track.
Keynotes, invited talks and panels printed in the proceedings are marked as such.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SHORT = config()["short"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Gang Li 0015"
KEYNOTE = re.compile(r"^keynote\b|\(keynote", re.I)
INVITED = re.compile(r"\(invited talk\)", re.I)
PANEL = re.compile(r"\(panel session", re.I)
SRC = re.compile(r"student research abstract", re.I)
SRC_TRACK = re.compile(r"\bSRC\b|student research", re.I)     # a track part "...: SRC" (Student Research Competition)
TALK_TRACK = {"keynote": "@keynote ", "keynote address": "@keynote ", "invited presentation": "@invited "}
# From SAC 2023 the dblp pages (and the proceedings) no longer head the poster papers and the student research
# abstracts apart: they stand in their track among the full papers. They are told apart by their length:
# a full paper of SAC has 6-10 pages, a poster paper or a student research abstract 2-4 pages.
SHORT_POSTERS_FROM = 2023
SHORT_PAGES = 4
# the message of a track's chairs: "Special track on X: editorial message", "X Track Editorial",
# "Message from the track chair", "X track (track introduction only)", "Bioinformatics track." (1-2 pages)
TRACK_MESSAGE = re.compile(r"editorial|editoral|track chairs?\b|track organizers|track description|"
                           r"track introduction|^special track on|^introduction to the .* track|track(: sac 2002)?\.?$", re.I)
VOLUME = re.compile(r"^(volume [iv]+:\s*|poster session:\s*|theme:\s*)+", re.I)


def code(pid):
    out = []
    for c in pid.lower():
        if c.isdigit():
            out.append("abcdefghij"[int(c)])
        elif c.isalpha():
            out.append(c)
        elif c == "/":
            out.append("x")
        else:
            out.append("y")
    return "Dblp" + "".join(out)


def clean_title(t):
    t = html.unescape(t).strip().replace("|", "/")
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t and t[:1] in "@#":
        t = "​" + t     # a title may not start like a command or a comment
    return t


def clean_track(t):
    t = clean_title(t).replace(";", ",").replace("|", "/")
    t = VOLUME.sub("", t)
    t = re.sub(r"(?i)\btheme:\s*", "", t)
    m = re.match(r"^(.+?): \1: (.*)$", t)          # "X: X: Y track" (dblp repeats the theme) -> "X: Y track"
    if m:
        t = f"{m.group(1)}: {m.group(2)}"
    if re.fullmatch(r"(?i)volume \d+", t):      # SAC 1992: the two volumes are not tracks
        t = ""
    return t


def span(pages):
    m = re.match(r"(\d+)(?:\s*-\s*(\d+))?$", (pages or "").strip())
    if not m:
        return 99
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    return b - a + 1


def first_page(pages):
    m = re.match(r"\d+", pages or "")
    return int(m.group()) if m else 10 ** 6


def read_tsv(path):
    return [l.split("\t") for l in pathlib.Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    ap.add_argument("--sections", required=True)
    ap.add_argument("--chairs")
    ap.add_argument("--extra", nargs="*", default=[])
    args = ap.parse_args()
    section = {k: s for k, s in read_tsv(args.sections)}
    lines = read_tsv(args.dblp) + [f + [""] * (8 - len(f)) for x in args.extra for f in read_tsv(x)]
    chairs = collections.defaultdict(dict)        # year -> track (folded) -> [Name#pid]
    if args.chairs:
        for year, track, people in read_tsv(args.chairs):
            chairs[int(year)][title_key(clean_track(track))] = [p for p in people.split(";") if p]
    # one id per dblp person, even when papers print the name in two ways: the most used spelling
    spellings = collections.defaultdict(collections.Counter)
    for f in lines:
        for a in html.unescape(f[4]).split(";"):
            if a:
                name, _, pid = a.rpartition("#")
                if pid:
                    spellings[pid][SUFFIX.sub("", name).strip()] += 1
    for year_chairs in chairs.values():
        for people in year_chairs.values():
            for a in people:
                name, _, pid = a.rpartition("#")
                if pid:
                    spellings[pid][SUFFIX.sub("", name).strip()] += 1
    main_name = {pid: sorted(c.items(), key=lambda x: (-x[1], x[0]))[0][0] for pid, c in spellings.items()}
    pid_of = {}

    def person(a):
        name, _, pid = a.rpartition("#")
        shown = SUFFIX.sub("", name).strip()
        if not pid:
            return shown
        full = f"{main_name[pid]} {code(pid)}"
        pid_of[name_key(full)] = pid
        return f"{shown} {{{full}}}"

    rows = collections.defaultdict(list)
    extra, skipped = collections.Counter(), collections.Counter()
    for f in lines:
        year, key, typ, title, authors, pages, doi = f[:7]
        year = int(year)
        if typ == "Editorship":
            continue
        people = [person(a) for a in html.unescape(authors).split(";") if a]
        if not people:
            skipped[year] += 1
            continue
        if key.startswith("doi:"):
            extra[year] += 1
        track = clean_track(section.get(key, ""))
        if track.lower() in TALK_TRACK:           # "Keynote Address": the talks of the keynote speakers
            typ = TALK_TRACK[track.lower()]
        rows[year].append((first_page(pages), key, clean_title(title), people, track, span(pages), typ))
    for year in sorted(rows):
        items = sorted(rows[year])
        only_extra = extra[year] == len(items)
        # the order of the tracks: as dblp lists them (by the first page of their papers)
        order, by_track = [], collections.defaultdict(list)
        for it in items:
            if it[4] not in by_track:
                order.append(it[4])
            by_track[it[4]].append(it)
        head = [f"# {SHORT} {year}"]
        if only_extra:
            head += ["# source: Crossref (https://api.crossref.org/), read 2026-12-14: the papers of the IEEE proceedings",
                     f"#   of the {year} Symposium on Applied Computing, which dblp does not list",
                     "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-04)",
                     "# A person is joined to a dblp person when exactly one SAC author or exactly one dblp person",
                     "# has the same full name; the others are written by name only.",
                     "# GAP: no sessions or session chairs (the proceedings list the papers only)."]
        else:
            head += [f"# source: https://dblp.org/db/conf/sac/ (tracks as headed on the dblp page of {year})",
                     "#   (dblp XML dump https://dblp.org/xml/ of 2026-12-04, read 2026-12-14)",
                     "# All papers of the proceedings as dblp lists them, track by track, in the order of their first pages."]
            if extra[year]:
                head.append(f"#   + {extra[year]} papers of the proceedings that dblp lacks, from Crossref (read 2026-12-14)")
            if any(order):
                head.append("# A track is written as a session; its chairs are the authors of the track's message"
                            " (until 2008) or of its \"Session details\" record in the ACM proceedings (from 2009).")
            else:
                head.append("# GAP: no tracks or sessions (the proceedings list the papers only).")
        head.append(f"# Left out: {skipped[year]} records with no authors.")
        body, seen, left = [], set(), []
        for track in order:
            its = by_track[track]
            messages = [it for it in its if TRACK_MESSAGE.search(it[2]) and it[5] <= 3 and track]
            chair_list = []
            for m in messages:
                for p in m[3]:
                    if p not in chair_list:
                        chair_list.append(p)
            for a in chairs[year].get(title_key(track), []):
                p = person(a)
                if p not in chair_list:
                    chair_list.append(p)
            if track:
                body.append(f"@session {track} | {'; '.join(chair_list)}")
            for it in its:
                _, key, title, people, _, n_pages, typ = it
                if it in messages:
                    left.append(f"# a message of the track chairs (front matter, chairs of the track): {title}")
                    continue
                tk = title_key(title)
                if tk in seen:
                    left.append(f"# dblp lists this paper twice, kept once: {title}")
                    continue
                seen.add(tk)
                kind = (typ if typ.startswith("@") else "@keynote " if KEYNOTE.search(title) else "@invited " if INVITED.search(title)
                        else "@panel " if PANEL.search(title)
                        else "@poster " if SRC.search(title) or SRC_TRACK.search(track)
                        or (year >= SHORT_POSTERS_FROM and n_pages <= SHORT_PAGES) else "")
                body.append(f"{kind}{title} | {'; '.join(people)}")
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {sum(1 for b in body if not b.startswith('@session'))} items, "
              f"{sum(1 for b in body if b.startswith('@session'))} tracks")
    # dblp ids of every person in every programme file
    path = DATA / "people.yaml"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    head = text.split(MARK)[0].rstrip() + "\n\n"
    old = {}
    for m in re.finditer(r"- \{id: (name:[a-z0-9-]+), dblp: \"([^\"]+)\"\}", text.split(MARK)[1] if MARK in text else ""):
        old[m.group(1)] = m.group(2)
    old.update(pid_of)
    used = set()
    for p in PROGRAMS.glob(f"{CONF}*.txt"):
        for m in re.finditer(r"\{([^}]+)\}", p.read_text(encoding="utf-8")):
            used.add(name_key(m.group(1)))
    body = [f"  - {{id: {k}, dblp: \"{old[k]}\"}}" for k in sorted(used) if k in old]
    if "info:" not in head:
        head += "info:\n"
    path.write_text(head + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"people.yaml: {len(body)} dblp ids")


if __name__ == "__main__":
    main()
