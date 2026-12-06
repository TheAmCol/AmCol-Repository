# Realizing Conservatism

Essential readings in the American conservative tradition, from the founding to today, in the order they appeared.

## How the site works

- `entries.js` holds the reading list. Every entry on the site comes from this file.
- `index.html`, `styles.css` and `app.js` are the page, its look and its search, filters and "mark as read".
- `images/chamber.jpg` is Samuel F. B. Morse's *The House of Representatives* (1822), a public-domain painting.

There is no build step. GitHub Pages serves these files exactly as they are.

## Adding a reading

Open `entries.js`, copy an existing entry, paste it near others from the same year, and change the details. The site sorts entries by `year`, so where you paste matters only for ties.

## Adding a section

Add a line to `SECTIONS` at the top of `entries.js`, for example `{ id: "religion", name: "Religion" }`, then give each entry for it `section: "religion"`. A section only appears as a tab once it's listed there.
