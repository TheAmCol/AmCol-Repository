# The American Collar Conservative Compendium

Essential readings in the American conservative tradition, from the founding to today, in the order they appeared.

## How the site works

- `hero.js` crossfades the large home-page portrait through the contributors (Burke first, then a random order, 3 seconds each).
- `index.html` and `home.js` are the home page: overview and large links to the Contributors, Schools, and Birth Map pages.
- `artworks.js` lists the paintings that dissolve one into the next, faded, behind those links (images in `images/art/`).
- `contributors.html` is the Contributors tab: the statement on what conservatism is, then every portrait. `gallery.js` draws the portraits there.
- `person.html` and `person.js` are each contributor's page, e.g. `person.html?id=burke`.
- `map.html` and `map.js` are the Birth Map. `map-data.js` holds the country outlines.
- `entries.js` holds the readings, which appear on each contributor's page.
- `contributors.js` holds the contributors: names, dates, birthplaces, and map coordinates.
- `styles.css` is the look of every page.

There is no build step. GitHub Pages serves these files exactly as they are. (The map outlines and painted portraits are generated once by the tools below and committed.)

## Adding a reading

Open `entries.js`, copy an existing entry, paste it near others from the same year, and change the details. The site sorts entries by `year`, so where you paste matters only for ties.

## Adding a section

Add a line to `SECTIONS` at the top of `entries.js`, for example `{ id: "religion", name: "Religion" }`, then give each entry for it `section: "religion"`. A section only appears as a tab once it's listed there.

## Adding a contributor or a portrait

Add a line to `contributors.js` with an `id`, name, dates, where they lived, birthplace, and its coordinates. Their portrait, map pin, and page appear automatically.

Portraits are sepia painted likenesses on a transparent background, kept untouched in `images/portraits/<id>.webp`. If several come on one sheet, `tools/split_portraits.py` separates them, in reading order:

    python3 tools/split_portraits.py sheet.png portrait-

The site shows a finished version of each, set into a loose sepia wash, in `images/painted/`. Rebuild those after adding a portrait:

    python3 tools/paint_portraits.py images/portraits images/painted

A source that comes out greyer than the rest can be warmed toward the usual orange-brown: list it in `tools/portrait_warm.json` with a strength (0.8 is used) and repaint; `tools/warm_portrait.py` does the warming, and the original in `images/portraits/` is left as it is.

If a source shows so much of the figure that the face comes out small next to the others, give it a zoom in `tools/portrait_zoom.json` (for example `"blainey": 1.35`) and repaint. What runs past the canvas at the foot or the sides is trimmed and faded. To repaint only some portraits, copy them into an empty folder and pass that folder as the first argument. The softened edge is kept narrow around the head, so faces in profile (a forehead, a nose, glasses) stay sharp; it widens into a loose, brushy edge from the shoulders down.

## Rebuilding the map outlines

Only needed to change the map's detail or projection. From a folder with `npm install world-atlas@2 topojson-client@3 d3-geo@3`:

    node tools/build_map.mjs map-data.js 50m

## Before every update

Run this so visitors' browsers fetch the new files instead of reusing old copies:

    python3 tools/stamp_versions.py

## Full texts on the site

Public-domain texts can be reprinted in full and read on the site (`reader.html?text=<id>`). From a Project Gutenberg plain-text file:

    python3 tools/import_gutenberg.py pg3330.txt texts/analects.js --title "The Analects" --author "Confucius" \
        --translator "James Legge" --source "https://www.gutenberg.org/ebooks/3330" \
        --language "Classical Chinese" --written "compiled after 479 BC" \
        --edition "from his *The Chinese Classics*" --cover images/covers/analects.webp --downloads

Then add `onsite: "analects"` to the reading-list entry in `entries.js` (instead of a `url`). Only reprint texts that are in the public domain.

The header above the contents shows the cover, word and chapter counts, reading and listening times, the original language, and buttons to start reading, listen, download, and visit the source. The options after `--source` are all optional; leave any out and that part of the header is skipped.

Long works without chapters (letters, essays), such as Burke's *Reflections*, use a second importer. It splits at the rows of asterisks in the Gutenberg text, keeps verse and tables as printed, keeps _italics_, and links the author's notes:

    python3 tools/import_letter.py tools/sources/burke-reflections-pg15679.txt tools/sources/reflections.json texts/reflections.js

The settings file (`tools/sources/reflections.json`) holds the title, header details, and a title for each section. Source files are kept in `tools/sources/`.

- **Cover:** `python3 tools/make_cover.py analects` (or `reflections`). The Analects recipe is in `make_cover.py`; others are in `tools/covers/<name>.py`. The Analects cover draws `images/covers/analects.webp` from a public-domain painting (`tools/data/met-landscape-49.jpg`, Metropolitan Museum of Art, via the Chinese Landscape Painting Dataset), and a map of the Zhou states (coastline from Natural Earth in `tools/data/china-coast.json`; rivers and capitals hand-placed and approximate). Fonts for it are in `tools/fonts/`.
- **No portraits on covers:** the covers carry a painting (or, for the Analects and the Federalist essays, a map, centred) and the title, but no contributor portraits.
- **Downloads:** `python3 tools/build_downloads.py analects` (or `reflections`) writes `downloads/<id>.pdf`, `.epub` and `.txt` from the same text, with notes linked in the PDF and EPUB. It needs pandoc for the EPUB. Run it again whenever the text or cover changes.

## Reading aloud

`player.js` adds a read-aloud bar to every full text: play and pause, previous and next chapter, a progress bar with a mark at each chapter (taller marks at each book), estimated time, speeds from 0.75× to 2×, and a voice menu. The word being read is shown in bold; clicking any word reads from there; each visitor's place is remembered in their browser.

Voices: the device's own voices (free, instant), or a natural AI voice (Kokoro-82M from Hugging Face) that downloads once to the visitor's device and runs there. With the AI voice the bold word is timed by estimate, because that model doesn't report word positions.

## Schools of thought

`schools.js` groups the thinkers by continent and then by school (Burkean, Fusionist, Xueheng School, and so on). To place a thinker, add their id from `contributors.js` to a school's `members`; a thinker can be in several schools, on more than one continent. To add a school, add an entry with an `id`, `name`, one-line `about` and `members` (which can be empty). The Schools tab (`schools.html`, drawn by `schools-view.js`) shows the whole list, and each thinker's page lists their schools with links back to it.

The continents are Europe, North America, South America, Africa, Asia, and Oceania, shown as side-by-side columns. Each column's map is drawn from Natural Earth data in an engraved-map style:

    node tools/continent_shapes.mjs <path to node_modules with d3-geo, topojson-client, and world-atlas> /tmp/continents.json
    python3 tools/make_continent_maps.py /tmp/continents.json

The Schools page opens with a globe (`schools-view.js`, drawn with d3-geo, kept in `vendor/` with its licence). Click or choose a continent and its schools open beside it; below, every school is listed in one row of continent columns. The globe's shapes are in `globe-data.js`: Natural Earth land (world-atlas 110m) joined into the site's six continents by geography, following the usual seven-continent model: Russia and Kazakhstan are cut at the Urals, the Ural River, and the Caspian; Mexico, Central America, and the Caribbean are North America (Trinidad and Tobago, Aruba, Bonaire, and Curaçao are South America); Sinai and Cyprus are Asia, Turkish Thrace Europe; Hawaii and New Guinea are Oceania. Small islands the 110m map lacks (the Pacific islands, the Kurils, the Aegean, the Lesser Antilles, and so on) are drawn in their true shapes from the 1:10m map, lightly simplified, and put on a continent by the same rules (overseas territories by where they lie: Réunion is Africa, Guadeloupe North America). South Georgia, Bouvet, Heard, and the French Southern Lands are drawn but on no continent. The rules are at the top of `tools/globe_data.mjs`. To rebuild it, from a folder with `npm install world-atlas@2 topojson-client@3 world-countries@5 polygon-clipping@0.15 d3-geo@3 topojson-simplify@3`:

    node tools/globe_data.mjs <that folder>/node_modules globe-data.js

The engraved continent maps are no longer shown on the Schools page. This writes `images/continents/<continent>.webp`. To add a continent, add it to `CONTINENTS` in `continent_shapes.mjs` and to `schools.js`.

Short single essays (such as Federalist Nos. 37 and 51) use `tools/import_essay.py` with a settings file in `tools/sources/`. Corrections to the source text are listed there as `[wrong, right]` pairs, each of which must match exactly once:

    python3 tools/import_essay.py tools/sources/federalist-37-avalon.txt tools/sources/federalist-37.json texts/federalist-37.js

A text's `sourceName` (for example "Avalon Project") labels its source button; Gutenberg texts are named automatically.

Documents copied from Founders Online use `tools/import_founders.py`. It keeps the document, strips the editors' note numbers (checking they run in order) and leaves out their notes, drops the editors' brackets, and applies the section breaks, symbol replacements, and corrections in the settings file. Hamilton's Report on Manufactures is built this way:

    python3 -I tools/import_founders.py tools/sources/report-on-manufactures.json tools/sources/hamilton-manufactures-founders.txt report-on-manufactures
    python3 -I tools/make_cover.py report-on-manufactures
    python3 -I tools/build_downloads.py report-on-manufactures

Maistre's Essay on the Generative Principle comes from a scanned book (the 1847 Boston translation, Internet Archive item `essayongenerativ00mais`), so it has its own pipeline in `tools/sources/generative-principle/`. `split2.py` reads the scan's text layer from the downloaded PDF (`gp.pdf`, not kept in the repository) into `pages.json`, splitting each page into text and footnotes (`overrides.json` fixes pages where the split guessed wrong). `assemble.py` joins the pages, numbers the footnotes 1–118, and ties them to their markers, applying line fixes from `edits.json` and `nedits.json`. `corrections.py` holds the proofreading corrections and restored Greek, each checked against the page images and each required to match exactly once; `build_gp.py` sets the verse passages and writes the text file. From that folder:

    python3 -I assemble.py && python3 -I corrections.py && python3 -I build_gp.py
    cd ../../.. && python3 -I tools/make_cover.py generative-principle && python3 -I tools/build_downloads.py generative-principle

Maistre's Letters on the Spanish Inquisition (the 1838 London edition, Internet Archive item `lettersonspanis00maisuoft`) was read afresh with Tesseract from the scan's own black-and-white text layer, because the Archive's text drops the book's many dashes. The scripts are in `tools/sources/letters-on-the-inquisition/`: `ocr.py` reads each page, `rules.py` finds the rule above each page's footnotes, `flat.py` and `assemble.py` join the pages into paragraphs and notes (`assembled.json`), and `build_inq.py` writes the text file. It settles letters Tesseract misreads in this typeface (c for e and the like) by checking the Archive's text (`archive.txt`), and applies the hand corrections in `corrections.py`, each checked against the page images. From that folder:

    python3 -I build_inq.py
    cd ../../.. && python3 -I tools/make_cover.py letters-on-the-inquisition && python3 -I tools/build_downloads.py letters-on-the-inquisition

Plato's Republic is Benjamin Jowett's translation from Project Gutenberg (EBook #1497; the file, `pg1497.txt`, is in `tools/sources/republic/`, taken from the GITenberg copy on GitHub). `build_republic.py` keeps the dialogue (Persons of the Dialogue and Books I–X) and leaves out Jowett's Introduction and Analysis; it keeps every paragraph (each change of speaker), turns double hyphens into dashes, and moves Jowett's twelve footnotes, set in brackets in that edition, into numbered notes. The cover uses Leo von Klenze's *Ideal View of the Acropolis and the Areopagus in Athens* (1846, Neue Pinakothek; `tools/data/klenze-acropolis.png`). From the site folder:

    python3 -I tools/sources/republic/build_republic.py tools/sources/republic/pg1497.txt texts/republic.js
    python3 -I tools/make_cover.py republic && python3 -I tools/build_downloads.py republic

Plato's Laws is built the same way from Project Gutenberg EBook #1750 (`tools/sources/laws/pg1750.txt`, from the GITenberg copy): `build_laws.py` keeps Books I–XII, leaves out Jowett's Introduction and Analysis and his Excursus, sets the speakers' names (in capitals in that edition) in ordinary type, splits the two places where speeches run together, and makes Jowett's bracketed references and glosses into numbered notes. The cover uses Francesco Hayez's *Ulysses at the Court of Alcinous* (1814–16, Museo di Capodimonte; `tools/data/hayez-ulysses-alcinous.png`, a small copy, 500 pixels wide).

    python3 -I tools/sources/laws/build_laws.py tools/sources/laws/pg1750.txt texts/laws.js
    python3 -I tools/make_cover.py laws && python3 -I tools/build_downloads.py laws

Plato's Gorgias comes from Project Gutenberg EBook #1672 (`tools/sources/gorgias/pg1672.txt`, from the GITenberg copy). It has no books, so `build_gorgias.py` divides it where Socrates turns from Gorgias to Polus and from Polus to Callicles (titles the site's own); otherwise it works like `build_laws.py`. The cover uses *St Paul Preaching at Athens* after Raphael's tapestry cartoon of about 1515–16 (`tools/data/raphael-paul-athens.png`, a small copy, 600 pixels wide).

    python3 -I tools/sources/gorgias/build_gorgias.py tools/sources/gorgias/pg1672.txt texts/gorgias.js
    python3 -I tools/make_cover.py gorgias && python3 -I tools/build_downloads.py gorgias

Plato's Symposium comes from Project Gutenberg EBook #1600 (`tools/sources/symposium/pg1600.txt`, from the GITenberg copy). `build_symposium.py` divides it at the speeches in praise of Love (titles the site's own), joins one paragraph the source breaks mid-sentence, makes Jowett's bracketed notes into numbered notes, and corrects two misspelt names in them. The cover uses Anselm Feuerbach's *Das Gastmahl des Platon* (1869, Staatliche Kunsthalle Karlsruhe; `tools/data/feuerbach-symposium.png`, a small copy, 500 pixels wide).

    python3 -I tools/sources/symposium/build_symposium.py tools/sources/symposium/pg1600.txt texts/symposium.js
    python3 -I tools/make_cover.py symposium && python3 -I tools/build_downloads.py symposium

Plato's Phaedo comes from Project Gutenberg EBook #1658 (`tools/sources/phaedo/pg1658.txt`, from the GITenberg copy). `build_phaedo.py` works like `build_symposium.py`, dividing the dialogue at its main turns (titles the site's own); Jowett's note quoting Milton's *Comus* runs over blank lines in the source, so it is lifted out whole and kept as verse. The cover uses Jacques-Louis David's *The Death of Socrates* (1787, Metropolitan Museum of Art; `tools/data/david-death-of-socrates.png`).

    python3 -I tools/sources/phaedo/build_phaedo.py tools/sources/phaedo/pg1658.txt texts/phaedo.js
    python3 -I tools/make_cover.py phaedo && python3 -I tools/build_downloads.py phaedo

Aristotle's Nicomachean Ethics (D. P. Chase's translation), Politics (William Ellis's) and Athenian Constitution (F. G. Kenyon's) come from Project Gutenberg EBooks #8438, #6762 and #26095, kept in `tools/sources/aristotle/` (from the GITenberg copies). One script builds all three, with each book's particular fixes described at its top:

    python3 -I tools/sources/aristotle/build_aristotle.py            # or: ethics, politics, athenian
    python3 -I tools/make_cover.py ethics && python3 -I tools/build_downloads.py ethics   # and politics, athenian-constitution

The painted covers share one layout, `tools/covers/lower_painting.py`: the painting starts below the title, fills the width, and runs to the foot, faded into the paper at its edges. Each recipe only names the painting, the part of it to use, and where to centre it. Cicero's On Duties (Walter Miller's translation, Loeb 1913) comes from Project Gutenberg EBook #47001, kept in `tools/sources/cicero/`; `build_duties.py` drops the facing Latin (paragraphs are sorted by counting English and Latin function words), splits chapters that run on mid-paragraph, turns the margin summaries into italic lines, and gathers Miller's lettered notes. His Treatise on the Laws (Francis Barham's translation, 1842) has no clean digital text, so it was read by OCR from a scan of Barham's *Political Works*, vol. II: the page text is in `tools/sources/cicero/laws-ocr/`, `laws_assemble.py` joins the pages, drops headlines and signatures, and splits the speeches, and `build_laws_cicero.py` applies a listed set of corrections (each change is written to `laws-changes.txt`) after a rare-word review. Barham's own spellings (expences, cotemporary) are kept. On the Republic (C. W. Keyes's Loeb translation, 1928, in the US public domain since 2024) comes from Attalus.org's transcription, saved as `tools/sources/cicero/republic/page1-7.txt`; `build_republic_cicero.py` drops the site's links, splits Cicero's chapters (with their section numbers in the headings, since Keyes's notes cite them), keeps his notes on the gaps in italics, numbers his footnotes through the work, and mends a short list of scanning errors. Scipio's Dream and the unplaced fragments are parts marked `notBook`, so the reader counts six books.

Five of Thomas Carlyle's books (Sartor Resartus, The French Revolution, On Heroes, Past and Present, and the Latter-Day Pamphlets) are built by one script, `tools/sources/carlyle/build_carlyle.py`, from the Gutenberg texts kept beside it. Gutenberg gives only Pamphlets I–V; VI–VIII come from tesseract OCR of the 1872 Chapman and Hall printing (Digital Library of India scan), kept page by page in `ldp-6-8-ocr/` and assembled and corrected by `ldp_assemble.py`, whose correction lists record the proofreading against the page images; each book's headings and notes are read by its own function there, and its covers share `tools/covers/carlyle_common.py`.

Three of John Henry Newman's books (Apologia pro Vita Sua, An Essay in Aid of a Grammar of Assent, Loss and Gain) are built the same way by `tools/sources/newman/build_newman.py`, which borrows the Carlyle script's paragraph rules; their covers use the same layout (`carlyle_common.py`, with Newman's name).

Four of Willa Cather's novels (The Song of the Lark, O Pioneers!, My Ántonia, Death Comes for the Archbishop) are built by `tools/sources/cather/build_cather.py` in the same way; it also sets the capitals that open each chapter in ordinary case.

Tocqueville's Democracy in America (Reeve's translation) is built as two texts, one per volume, by `tools/sources/tocqueville/build_tocqueville.py`, which rejoins Gutenberg's split chapters, links the lettered footnotes, and divides the appendix notes between the volumes.

Augustine's Confessions, in E. B. Pusey's translation (1838), comes from the Christian Classics Ethereal Library's PDF, read with `pdftotext -layout` into `tools/sources/augustine/confessions-ccel-layout.txt`; `build_confessions.py` sets each chapter's summary from the edition's contents in italics at its head, mends words broken at line ends, sets the quoted verse as verse, and mends a few misprinted quotation marks.

The Mencius is Robert Eno's *Online Teaching Translation* (2016), which is **not in the public domain**: Eno makes it free for not-for-profit educational and personal use, and the site uses it on those terms. A text in copyright carries `rights` (and a short `rightsShort`) in its `window.TEXT`; the reader page and the downloads print these in place of "Public domain". `tools/sources/mencius/build_mencius.py` reads Eno's PDF (not kept in the repository; see the script for where to get it): the body and his margin notes are told apart by font, each note becomes a numbered note marked beside its line, and the chronology table is kept as printed. Chinese characters in a PDF download come from a small font made for each text by `tools/cjk_subset.py`. A chapter may carry a `title` (shown as it stands) instead of a `label` (shown as "Chapter …").

Texts transcribed by the Text Creation Partnership (Evans, EEBO, and ECCO; Phase I texts are CC0) can be read from their TEI XML with `tools/import_tcp.py`, which works the same way, with fills for illegible spots (`gaps`).

The Federalist No. 37 cover map shows the colonies as they stood in 1775: each trimmed at the Proclamation Line of 1763, Maine labelled as part of Massachusetts, and Vermont shaded as land claimed by New York and New Hampshire. To rebuild its data:

    node tools/thirteen_states.mjs <node_modules with us-atlas and topojson-client>   # state outlines
    python3 tools/clip_colonies.py                                                   # trim at the line (needs shapely)

The line (`tools/data/proclamation-line-1763.json`) was traced from a reference map and fitted to real coordinates; it is approximate (about 15 km), and is set by hand across the top of New York.

Kuehnelt-Leddihn's The Menace of the Herd (1943) and Liberty or Equality (1952) are read from the Mises Institute's scans (`moh.pdf` and `loe.pdf` in `tools/sources/kuehnelt/`, not kept in the repository). `pages.py` reads each page's words and their sizes from `pdftotext -bbox` (joining letter-spaced words and marking small raised figures as note markers); `build_kuehnelt.py` finds chapters, paragraphs, and the asterisked footnotes at each page's foot, reads the endnotes (Liberty or Equality from the same word boxes; The Menace of the Herd's Appendix I from `moh_notes.py`, which reads the `-layout` text and repairs letter-spaced words), and ties the printed figures in the text to the notes by a monotone alignment that tolerates misread figures. Hand fixes — figures the scan's OCR lost, notes run together, chapter initials, and the scraps of charts — are listed in the script, each checked against the page images. From the site folder:

    python3 -I tools/sources/kuehnelt/build_kuehnelt.py            # or: menace-of-the-herd, liberty-or-equality

Federalist covers share one design (`tools/covers/federalist_common.py`); each essay's recipe (`federalist-37.py`, `federalist-51.py`) just sets its number. Copy one for the next essay.



Opening a school in the globe's panel tints, in a deeper red, the countries where its thinkers were active, on that school's continent. Those countries are listed for each thinker in `window.ACTIVE_IN` at the end of `contributors.js` (ISO three-letter codes, by today's borders; a country split between continents can be narrowed, as `TUR@Asia`). The country outlines come from `globe-data.js`, which `tools/globe_data.mjs` now builds with each country's share of each continent as well as the joined continents. Only one school is open at a time in the panel; the lists below the globe open freely and do not tint.
