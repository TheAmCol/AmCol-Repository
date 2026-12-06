# The American Collar Conservative Compendium

Essential readings in the American conservative tradition, from the founding to today, in the order they appeared.

## How the site works

- `index.html` and `home.js` are the home page: overview, starting path, eras and the contributor portraits.
- `reading.html` and `app.js` are the full reading list with search, filters and "mark as read".
- `entries.js` holds the reading list. Every entry on the site comes from this file.
- `contributors.js` holds the portraits on the home page: names, life dates and where each lived.
- `styles.css` is the look of every page.
- `images/chamber.jpg` is Samuel F. B. Morse's *The House of Representatives* (1822), a public-domain painting.

There is no build step. GitHub Pages serves these files exactly as they are.

## Adding a reading

Open `entries.js`, copy an existing entry, paste it near others from the same year, and change the details. The site sorts entries by `year`, so where you paste matters only for ties.

## Adding a section

Add a line to `SECTIONS` at the top of `entries.js`, for example `{ id: "religion", name: "Religion" }`, then give each entry for it `section: "religion"`. A section only appears as a tab once it's listed there.

## Adding a contributor or a portrait

Add a line to `contributors.js`. Until someone has a portrait, their spot shows their initials.

Portraits are sepia painted likenesses on a transparent background, kept untouched in `images/portraits/`. If several come on one sheet, `tools/split_portraits.py` separates them, in reading order:

    python3 tools/split_portraits.py sheet.png portrait-

The site shows a finished version of each one, set into a loose sepia wash with its edges dissolved, in `images/painted/`. Rebuild those after adding a portrait:

    python3 tools/paint_portraits.py images/portraits images/painted

Then add `image: "images/painted/name.webp"` to that person's line.
