// Saves the thirteen states as they stood in 1788 (lon/lat outer rings) for the Federalist cover:
// tools/data/thirteen-states.json. West Virginia is joined to Virginia (it split off in 1863);
// Maine is kept as its own shape but labelled as part of Massachusetts on the cover.
//   node tools/thirteen_states.mjs <path to node_modules with us-atlas and topojson-client>
import fs from "fs"; import path from "path";
const nm = process.argv[2];
const { feature, merge } = await import(path.join(nm, "topojson-client/src/index.js"));
const us = JSON.parse(fs.readFileSync(path.join(nm, "us-atlas/states-10m.json")));
const geoms = us.objects.states.geometries;
const byName = n => geoms.filter(g => g.properties.name === n);
const STATES = {
  "New Hampshire": ["New Hampshire"], "Massachusetts": ["Massachusetts"], "Maine": ["Maine"], "Rhode Island": ["Rhode Island"],
  "Connecticut": ["Connecticut"], "New York": ["New York"], "New Jersey": ["New Jersey"], "Pennsylvania": ["Pennsylvania"],
  "Delaware": ["Delaware"], "Maryland": ["Maryland"], "Virginia": ["Virginia", "West Virginia"],
  "North Carolina": ["North Carolina"], "South Carolina": ["South Carolina"], "Georgia": ["Georgia"],
  "Vermont": ["Vermont"],   // not one of the thirteen: claimed by New York and New Hampshire
};
const out = {};
for (const [name, parts] of Object.entries(STATES)) {
  const g = merge(us, parts.flatMap(byName));                       // one outline, no inner borders
  const polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
  out[name] = polys.map(p => p[0].map(([x, y]) => [+x.toFixed(3), +y.toFixed(3)]))
    .filter(r => r.length > 3 && !(r.length < 12 && Math.abs(r[0][0] - r[5 % r.length][0]) < 0.02));  // drop specks
}
fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), "data", "thirteen-states.json"), JSON.stringify(out));
console.log(Object.entries(out).map(([k, v]) => k + " " + v.reduce((a, r) => a + r.length, 0)).join(", "));
