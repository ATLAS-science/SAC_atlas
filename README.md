# SAC Authors Atlas

**Open the atlas: https://atlas-science.github.io/SAC_atlas/**

A map of the people of **SAC (the ACM/SIGAPP Symposium on Applied Computing)**, a large yearly symposium on
the applications of computing, organised by ACM SIGAPP (the Special Interest Group on Applied Computing) and
held every year in February, March or April, in the USA until 1999 and since then in many countries.
SAC is made of some forty **tracks** a year: topic sections with their own chairs and programme committees,
from artificial intelligence and databases to computer security, software engineering and health informatics.

- Every circle is a person who wrote a paper at SAC.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's SAC papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

The atlas has the papers of SAC 1986 (the one-day Workshop on Applied Computing in Stillwater, Oklahoma, counted
by SAC as its 1st meeting), of the Workshops on Applied Computing 1988 (Tulsa) and 1989 (Stillwater), and of every
SAC from 1990 (5th, Fayetteville) to SAC 2026 (41st, Thessaloniki). No meeting was held in 1987, but SAC counts
the year (SAC 2026 = 41st).
The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

- **Tracks**: every track of a year is shown as a session. Its chairs are the authors of the track's message
  in the proceedings (until 2008) or of the track's "Session details" record in the ACM proceedings (from 2009).
- **Posters**: the poster papers of the tracks and the student research abstracts (the posters of the Student
  Research Competition) are counted as posters, apart from the full papers. Until 2022 the proceedings head
  them apart. From 2023 they stand in their track among the full papers, and they are told apart by their
  length: a full paper of SAC has 6-10 pages, a poster paper or a student research abstract 2-4 pages.
- **Talks**: the keynotes, invited talks, panels and tutorials are shown with a label and counted apart from
  the papers. Some of them are printed in the proceedings; most are known only from the conference programmes
  (see below).

## Where the data come from

- **Papers and authors**: from **dblp**, the computer science bibliography (https://dblp.org/db/conf/sac/):
  every paper of the ACM proceedings with its authors, read from the dblp XML dump (https://dblp.org/xml/).
  The tracks are the headings of the dblp tables of contents. `tools/import_dblp.py` turns this into one text
  file per year in [`data/programs/`](data/programs/).
- **Completeness check**: every year was compared once with Crossref (https://www.crossref.org/), the records of
  the ACM proceedings. dblp lists every paper of the proceedings except six, which were added (SAC 2004, 2006,
  2007, 2015) together with eleven track introductions of SAC 2000; the other differences are front matter.
- **SAC 1990 and 1991** were printed by the IEEE Computer Society and are not in dblp: their 140 papers come
  from the Crossref records of those proceedings. An author there is joined to a dblp person when exactly one
  SAC author of the years around it, or exactly one dblp person, has a fitting name; the others are shown by name.
- **Track chairs** from 2009: the "Session details" records of the ACM proceedings in Crossref. A chair is joined
  to a dblp person in the same way.
- **Keynotes, invited talks, panels and tutorials** of 1990 and 1995-2026: from the programme,
  keynote and tutorial pages of each year on https://www.sigapp.org/sac/ (for 2001: the final programme on
  https://web.archive.org/; read once, saved as
  [`data/programme/sac<year>.json`](data/programme/) with the address of each page). `tools/add_programme.py`
  adds them to the files of `tools/import_dblp.py`; a keynote or panel printed in the proceedings is shown once.
  Cancelled tutorials are left out. A speaker is joined to a dblp person when exactly one SAC author, or exactly
  one dblp person, has this full name (some were checked by hand); the others are shown by name.
- **SAC 1988 and 1989** (Workshop on Applied Computing) are in no bibliographic database. Their papers, sessions
  and session chairs come from the scanned proceedings and programmes on https://www.sigapp.org/sac/sac1988/ and
  https://www.sigapp.org/sac/sac1989/. Authors are joined to dblp persons in the same way.
- **Dates and places**: the dblp records of the proceedings (taken from the ACM proceedings), for 1990 and 1991
  the Crossref records of the IEEE proceedings. They are in [`data/workshops.yaml`](data/workshops.yaml).

## How a person is found

dblp gives every author an id of their own and keeps people with the same name apart
("Gang Li 0001", "Gang Li 0015"). The atlas follows dblp exactly: one dblp person is one circle,
and the circle links to the person's dblp page. If dblp is wrong (one person split in two, or two
people joined), the fix is a line in [`data/people.yaml`](data/people.yaml). Even better, tell dblp,
so that every user of dblp gets the fix.

## Not in yet

- The keynotes, tutorials and panels of 1986 and 1991-1994 (no programme found); the presenters of the
  two tutorials of 1996 (the programme names none); the title of the 1989 keynote and the second-day invited
  address of 1990.
- The chairs of some tracks (where the proceedings name none), and the session chairs at the symposium itself.
- Affiliations.

## One of several conference atlases

This atlas is built with the same tools and the same data format as the other conference atlases
(for example the [IWLS Authors Atlas](https://github.com/ATLAS-science/IWLS_ATLAS)). Every build also writes
[`docs/exchange.json`](docs/exchange.json) in the shared format described in
[`CONFERENCE-ATLAS.md`](CONFERENCE-ATLAS.md), so that a combined atlas can follow one person
across conferences.

## Files

| File | What it is |
|---|---|
| `data/atlas.yaml` | settings of this atlas: name, links, texts of the page |
| `data/programs/sac<year>.txt` | the papers of one symposium, track by track ([format](data/programs/README.md)) |
| `data/workshops.yaml` | number, year, dates and place of every SAC |
| `data/people.yaml` | fixes to dblp, and the dblp id of every person |
| `data/authors.csv` | one line per person: name, papers, co-authors, group |
| `data/papers.csv` | one line per paper |
| `data/layout.json` | positions of the circles (kept between builds) |
| `docs/index.html`, `docs/atlas.js` | the web page (served by GitHub Pages) |
| `docs/exchange.json` | all data in the shared format of the conference atlases |
| `tools/` | the scripts below |

## Building it again

```
pip install -r requirements.txt
python3 tools/import_dblp.py --dblp dblp-sac-all.tsv --sections sections.tsv --chairs chairs.tsv \
    --extra extra-sac.tsv              # the papers (see the top of the script for the input files)
python3 tools/check_atlas.py           # are the data files correct?
python3 tools/build_atlas.py           # build docs/atlas.js, docs/exchange.json, data/*.csv, data/stats.json
python3 tools/build_atlas.py --layout  # the same, with new positions for everyone
```

The page uses [vis-network](https://visjs.github.io/vis-network/) for the drawing.

## Visit counter

The page counts visits with [GoatCounter](https://www.goatcounter.com/). It sets no cookies and
stores no personal data: only the page, the site a visitor came from, the country, the browser
and the screen size.
To tell people from robots, it also notes, once per visit, what the visitor looks like: a person (moved about the page,
stayed for a minute, opened an author's card), a robot (its browser names a device that cannot exist) or no movement at
all. It never notes which author, nor what was typed.
