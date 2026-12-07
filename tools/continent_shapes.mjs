// Projects land, borders and a graticule for each continent map (used by make_continent_maps.py).
//   node tools/continent_shapes.mjs <path to node_modules> <out.json>
import fs from "fs";
import path from "path";
const nm = process.argv[2], out = process.argv[3];
const { geoAzimuthalEqualArea, geoPath, geoGraticule10 } = await import(path.join(nm, "d3-geo/dist/d3-geo.mjs"));
const { feature, mesh } = await import(path.join(nm, "topojson-client/src/index.js"));
const land = JSON.parse(fs.readFileSync(path.join(nm, "world-atlas/land-50m.json")));
const countries = JSON.parse(fs.readFileSync(path.join(nm, "world-atlas/countries-50m.json")));
const LAND = feature(land, land.objects.land);
const BORDERS = mesh(countries, countries.objects.countries, (a, b) => a !== b);
const W = 1200, H = 900;
const CONTINENTS = {   // centre and the box to fit (west, south, east, north)
  "europe":                  { c: [15, 52],  box: [-24, 35, 45, 71] },
  "north-america":           { c: [-100, 47], box: [-135, 22, -55, 72] },
  "south-central-america":   { c: [-72, -12], box: [-105, -56, -34, 30] },
  "asia":                    { c: [100, 34],  box: [58, -8, 146, 62] },
  "oceania":                 { c: [150, -28], box: [112, -48, 180, -2] },
  "africa":                  { c: [20, 2],    box: [-20, -36, 53, 38] },
};
// project to a list of rings / lines of [x, y]
function rings(proj, geo) {
  const acc = []; let cur = null;
  const ctx = { moveTo(x, y) { cur = [[+x.toFixed(1), +y.toFixed(1)]]; acc.push(cur); }, lineTo(x, y) { cur.push([+x.toFixed(1), +y.toFixed(1)]); }, closePath() {}, arc() {} };
  geoPath(proj, ctx)(geo);
  return acc.filter(r => r.length > 1);
}
const result = {};
for (const [id, { c, box }] of Object.entries(CONTINENTS)) {
  const [w, s, e, n] = box, pts = [];
  for (let i = 0; i <= 20; i++) { const t = i / 20; pts.push([w + (e - w) * t, s], [w + (e - w) * t, n], [w, s + (n - s) * t], [e, s + (n - s) * t]); }
  const proj = geoAzimuthalEqualArea().rotate([-c[0], -c[1]]).fitExtent([[30, 30], [W - 30, H - 30]], { type: "MultiPoint", coordinates: pts }).clipExtent([[-10, -10], [W + 10, H + 10]]);
  result[id] = { land: rings(proj, LAND), borders: rings(proj, BORDERS), graticule: rings(proj, geoGraticule10()) };
}
fs.writeFileSync(out, JSON.stringify(result));
console.log(Object.entries(result).map(([k, v]) => k + ": " + v.land.length + " land rings").join("; "));
