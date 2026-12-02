# mehrhardt.github.io

Personal academic website, served by GitHub Pages from `index.html`.

`index.html` is **generated**: edit the files below, then run the build.

## Where things are

| What you want to change | Edit |
| --- | --- |
| Mission statement, About me text, contact details, footer links | `data/content/profile.yaml` |
| News (newest first; older items go into the collapsed archive) | `data/content/news.yaml` |
| Group members, current and former | `data/content/group.yaml` |
| "Joining the group" text | `data/content/joining.md` |
| Employment, education, link to the full CV | `data/content/cv.yaml` |
| Teaching | `data/content/teaching.yaml` |
| Useful links | `data/content/links.yaml` |
| Publications and presentations | the CV in `/Users/me549/claude/cv/latex`: `cv.tex`, `data/categories.tex` (which entries are listed) and `data/bib/*.bib` (see `CV_DIR` in `src/build_publications.py`) |
| Page structure (sections, order, headings) | `src/index.html` |
| Look (fonts, colours, spacing) | `src/page-style.css` |
| Behaviour (opening and closing the news archive) | `src/news-archive-toggle.js` |

Text fields use Markdown: `[link text](https://...)`, `**bold**`, `*italic*`.

## Build

```bash
pip install -r requirements.txt   # once
python src/build.py
```

`src/build.py` rebuilds the publication and presentation lists from the BibTeX files
(via `src/build_publications.py`) and writes `index.html`. If the BibTeX files cannot be
read, it reuses the lists from the previous build in `generated/`.

Preview locally with `python -m http.server` and open <http://localhost:8000>.
Commit `index.html` together with your content changes; GitHub Pages serves it as is.

## Files for download

`data/` holds everything people can download, one folder per kind:

| Folder | Contents | Linked from |
| --- | --- | --- |
| `data/slides/` | talk slides | BibTeX files |
| `data/posters/` | posters | BibTeX files |
| `data/theses/` | theses | `data/content/cv.yaml` |
| `data/teaching/` | course descriptions, lecture notes | `data/content/teaching.yaml` |
| `data/cv/` | full CV | `data/content/cv.yaml` |

Files are named `YYYYMM_Event_Ehrhardt.pdf`. If you move or rename a file that a BibTeX
entry links to, add it to `MOVED_FILES` in `src/build.py` (or update the BibTeX `url`).
Links to `https://mehrhardt.github.io/data/...` are turned into relative links by the build.

`data/images/` holds the photos and footer icons, and `data/content/` the text of the page (see above).
