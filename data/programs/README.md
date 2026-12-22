# Programme files

One text file per conference, `<id><year>.txt` (sac2025.txt). SAC has up to five hundred papers a year, so these
files are not copied by hand: `tools/import_dblp.py` writes them from dblp
(https://dblp.org/db/conf/sac/), which lists every paper of the proceedings with its authors.
The file is named in `data/workshops.yaml` (field `program`).

## Format

One item per line. `|` separates the title from the people, `;` separates people.

```
# IWSBP 2022 (15th)
# source: https://www.informatik.uni-bremen.de/iwsbp/2022/program.php (fetched 2026-12-02)
# Corrections of the page are written here, one by one.
@session Session 1: Retiming | Chair One; Chair Two
Characterization of Feasible Retimings | Philip Chong; Robert K. Brayton
@keynote Title of the keynote | Speaker
@panel Title of the panel | Qiang Xu [moderator]; Panelist One; Panelist Two
```

- A line with no `@` is a **paper** of the workshop.
- `@industry`, `@demo`, `@poster`, `@journal`: an industry paper, a demonstration, a poster, a journal paper
  presented at the conference. They make co-author links like a paper, and every kind is counted apart.
  A line with no `@` becomes one of them when its session or its title says so ("Poster Session 2",
  "Live demonstration: ..."), or when the field `kinds` of `data/atlas.yaml` names its session.
- `@track industry Industry Track`: the lines below are industry papers of the "Industry Track" (this name is
  shown with each of them), until the next `@track`; `@track` alone goes back to the main part.
- `@keynote`, `@invited`, `@talk`, `@panel` are talks that are not papers.
  They are shown in the atlas, but they never change the paper numbers.
- `@session` starts a session and names its chairs (the part after `|` may be empty).
  Papers and talks below it belong to that session until the next `@session`.
- A role in square brackets: `[moderator]`, `[organizer]`. Chairs get the role `chair`.
- A fuller name in braces, when the printed one would be mixed up with another person:
  `C. Liu {C. L. Liu}` (printed "C. Liu", but this is C. L. Liu, not the C. Liu of 2003).
- Lines starting with `#` are comments.

## Rules

- Names are written "Given Surname", as printed. Names printed "Surname, Initial."
  are turned around ("Acosta, A.J." -> "A.J. Acosta").
- An obvious typo of the page is corrected, and the correction is written in a
  comment at the top of the file ("Sapatneker" -> Sapatnekar). Nothing else is changed.
- Affiliations, times and rooms are left out.
- Each file says where it was copied from and when (`# source:` line).
- Known gaps are written at the top of the file with the word `GAP`.

## People carry their dblp id

In these files every person is written `Name {Name Dblp<letters>}`, for example
`Gang Li {Gang Li Dblpgcxccffyfb}`. The page shows "Gang Li"; the part in braces is the
dblp person id written in letters (digits 0-9 -> a-j, "/" -> x, "-" -> y). So two people
with one name (dblp: "Gang Li 0015", "Gang Li 0001") stay two circles, and one person whose
name is printed in two ways stays one circle.


## SAC: keynotes, tutorials and panels from the programmes

dblp lists the papers of the proceedings only. The keynotes, invited talks, panels and tutorials of SAC 1990 and
1995-2026 were read once from the programme pages on https://www.sigapp.org/sac/ (2001: the final programme, from
its copy on https://web.archive.org/) and saved as `data/programme/sac<year>.json` (source and date inside).
After `tools/import_dblp.py`, `tools/add_programme.py` adds them at the end of each file (sessions "Keynotes",
"Invited talks", "Panels", "Tutorials"):

- a keynote, invited talk or panel that the proceedings print is moved there from its track (shown once);
  it keeps the title and names of the proceedings and gets the moderator and panelists of the programme;
- a tutorial is a talk (`@talk`);
- SAC 1988 and 1989 are not in dblp: their whole files (papers, sessions, chairs) are written from
  `data/programme/sac1988.json` and `sac1989.json`, read from the scanned proceedings and programmes.

Run: `python3 tools/import_dblp.py ... && python3 tools/add_programme.py`
