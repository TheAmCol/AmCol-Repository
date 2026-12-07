// Saves eastern U.S. state outlines (lon/lat) for the Federalist cover: tools/data/thirteen-states.json
//   node tools/thirteen_states.mjs <path to node_modules with us-atlas and topojson-client>
import fs from "fs"; import path from "path";
const nm = process.argv[2];
const { feature } = await import(path.join(nm, "topojson-client/src/index.js"));
const us = JSON.parse(fs.readFileSync(path.join(nm, "us-atlas/states-10m.json")));
const keep = ["New Hampshire","Massachusetts","Maine","Rhode Island","Connecticut","New York","New Jersey","Pennsylvania","Delaware","Maryland",
  "Virginia","West Virginia","North Carolina","South Carolina","Georgia","Vermont","Ohio","Kentucky","Tennessee","Alabama","Florida","Michigan","Indiana","Mississippi"];
const out = {};
for (const f of feature(us, us.objects.states).features) {
  if (!keep.includes(f.properties.name)) continue;
  const polys = f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates;
  out[f.properties.name] = polys.map(p => p[0].filter((pt, i) => i % 2 === 0 || i === p[0].length - 1).map(([x, y]) => [+x.toFixed(3), +y.toFixed(3)]))
    .filter(r => r.length > 3);
}
fs.writeFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), "data", "thirteen-states.json"), JSON.stringify(out));
console.log(Object.keys(out).length, "states");
