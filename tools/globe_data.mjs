// Builds globe-data.js for the Schools page globe: the site's six continents as land masses,
// drawn by geography rather than by country, plus faint country borders.
//   node tools/globe_data.mjs <node_modules with world-atlas, topojson-client, world-countries, polygon-clipping> globe-data.js
// Countries (Natural Earth via world-atlas 110m) start on their region's continent (world-countries), then:
//   - Russia and Kazakhstan are cut at the Urals and the Ural River: the west is Europe, the east Asia;
//   - Egypt's Sinai is Asia; Turkish Thrace is Europe; Cyprus is Asia;
//   - French Guiana is South America; Hawaii is Oceania; New Guinea (with the Aru Islands) is Oceania;
//   - small Pacific islands missing from the 110m map are added to Oceania as dots (ISLANDS below);
//   - Mexico, Central America (to the Panama–Colombia border) and the Caribbean are North America,
//     except Trinidad and Tobago, Aruba, Bonaire and Curaçao, which sit on the South American shelf.
// Each continent's pieces are then joined, so its land shows no inner borders.
import fs from "fs";
import { createRequire } from "module";
const NM = process.argv[2], require = createRequire(NM + "/");
const { feature, mesh } = require("topojson-client");
const pc = require("polygon-clipping");
const { geoArea, geoCircle } = await import(NM + "/d3-geo/dist/d3-geo.mjs");
const world = JSON.parse(fs.readFileSync(NM + "/world-atlas/countries-110m.json"));
const countries = JSON.parse(fs.readFileSync(NM + "/world-countries/countries.json"));
const byNum = {}, byName = {};
for (const c of countries) { if (c.ccn3) byNum[c.ccn3] = c; byName[c.name.common] = c; }

const SCA = "South America", NA = "North America";
function regionOf(c) {
  if (!c) return null;
  if (c.cca3 === "MEX") return NA;
  if (c.cca3 === "CYP") return "Asia";
  if (["Europe", "Africa", "Asia", "Oceania"].includes(c.region)) return c.region;
  if (["TTO", "ABW", "BES", "CUW"].includes(c.cca3)) return SCA;   // on the South American shelf
  if (c.region === "Americas") return c.subregion === "South America" ? SCA : NA;
  return null;
}
const FIX = { "Kosovo": "Europe", "N. Cyprus": "Asia", "Somaliland": "Africa", "W. Sahara": "Africa", "Fr. S. Antarctic Lands": null };

// Asia's side of the Urals, the Ural River and the Caspian (lon, lat), closed round by the east and the pole
// (east edge at 360: land across the date line is unwrapped to longitudes past 180 before cutting)
const EAST_OF_URALS = [[[66.6, 89], [66.6, 69.5], [65, 67.5], [61, 64.5], [59.6, 61.5], [59.2, 58.5], [59.6, 55.5], [58.8, 53.2],
  [58, 51.6], [55.5, 51.2], [53, 51.3], [51.6, 50.6], [51.8, 48.8], [51.6, 47.2],
  // from the Ural's mouth out into the Caspian, west of the Mangyshlak peninsula and Aktau
  [50.6, 46.3], [49.4, 45.2], [49.6, 43.6], [50.6, 41.5], [51.5, 40], [360, 40], [360, 89], [66.6, 89]]];
const SINAI = [[[32.32, 31.9], [32.34, 31.2], [32.56, 30.2], [32.55, 29.9], [33.1, 28.4], [34.2, 27.3], [36, 27.3], [36, 32.5], [32.32, 31.9]]];

function centre(poly) { const r = poly[0]; let x = 0, y = 0; r.forEach((p) => { x += p[0]; y += p[1]; }); return [x / r.length, y / r.length]; }
const other = [];
const pieces = {};   // continent -> list of polygons
const add = (cont, multi) => { if (cont) for (const p of multi) (pieces[cont] = pieces[cont] || []).push(p); };

for (const g of world.objects.countries.geometries) {
  const name = g.properties.name;
  if (name === "Antarctica") continue;
  const base = name in FIX ? FIX[name] : regionOf(byNum[g.id] || byName[name]);
  if (!base) console.log("no continent:", name);
  const geom = feature(world, g).geometry;
  const polys = geom.type === "Polygon" ? [geom.coordinates] : geom.coordinates;
  for (let poly of polys) {
    const ls = poly[0].map((p) => p[0]);
    if (Math.max(...ls) - Math.min(...ls) > 180) poly = poly.map((r) => r.map((p) => [p[0] < 0 ? p[0] + 360 : p[0], p[1]]));
    const [x, y] = centre(poly);
    const lons = poly[0].map((p) => p[0]);
    if (name === "Russia" || name === "Kazakhstan") {
      if (Math.min(...lons) < 0 || Math.min(...lons) > 70) { add("Asia", [poly]); continue; }   // the far east, across the date line
      if (Math.max(...lons) < 55 || (y > 70 && x < 70)) { add("Europe", [poly]); continue; }  // Kaliningrad, Crimea; Novaya Zemlya, Franz Josef Land
      add("Asia", pc.intersection([poly], EAST_OF_URALS)); add("Europe", pc.difference([poly], EAST_OF_URALS)); continue;
    }
    if (name === "Egypt") { add("Asia", pc.intersection([poly], SINAI)); add("Africa", pc.difference([poly], SINAI)); continue; }
    if (name === "Turkey") { add(x < 29 ? "Europe" : "Asia", [poly]); continue; }   // Thrace is its own piece, west of the Bosphorus
    if (name === "France" && y < 10) { add(SCA, [poly]); continue; }                              // French Guiana
    if (name === "United States of America" && y < 25 && x < -150) { add("Oceania", [poly]); continue; }   // Hawaii
    if (name === "Indonesia" && x > 133) { add("Oceania", [poly]); continue; }                   // western New Guinea, Aru
    if (!base) { other.push(poly); continue; }   // land on no continent (the Kerguelen Islands): drawn, not chosen
    add(base, [poly]);
  }
}
// Pacific islands too small for the 110m map, marked as dots so Oceania's island chains show:
// Micronesia, Melanesia's outliers and Polynesia (with Easter Island and the Hawaiian chain).
const ISLANDS = {
  "Palau": [[134.5, 7.5]],
  "Mariana Islands": [[144.8, 13.4], [145.7, 15.1], [145.7, 16.8], [145.8, 18.1], [145.2, 20.5]],
  "Federated States of Micronesia": [[138.1, 9.5], [144.3, 8.7], [151.8, 7.4], [158.2, 6.9], [163, 5.3]],
  "Marshall Islands": [[162.3, 11.5], [165.4, 11.6], [167.7, 9.2], [169.6, 6], [171.4, 7.1], [169.8, 11.1]],
  "Wake Island": [[166.6, 19.3]],
  "Nauru": [[166.9, -0.5]],
  "Kiribati": [[173, 1.4], [174.8, -1.4], [-171.7, -2.8], [-157.4, 1.9], [-159.4, 3.9], [-162.1, 5.9]],
  "Tuvalu": [[176.1, -5.7], [178.5, -7.5], [179.2, -8.5]],
  "Tokelau": [[-171.8, -9.2]],
  "Wallis and Futuna": [[-176.2, -13.3], [-178.1, -14.3]],
  "Samoa": [[-172.4, -13.6], [-171.8, -13.9], [-170.7, -14.3], [-169.5, -14.2]],
  "Tonga": [[-174, -18.65], [-174.35, -19.8], [-175.2, -21.2]],
  "Niue": [[-169.9, -19.05]],
  "Cook Islands": [[-158, -9], [-165.8, -10.9], [-159.8, -18.85], [-159.8, -21.2], [-157.9, -20]],
  "French Polynesia": [[-140.1, -8.9], [-139, -9.8], [-147.6, -15.1], [-145.6, -16.3], [-142.5, -16.8], [-140.9, -18.1],
    [-149.4, -17.65], [-151.75, -16.5], [-134.95, -23.1], [-149.5, -23.35], [-151.35, -22.45]],
  "Pitcairn Islands": [[-130.1, -25.07]],
  "Easter Island": [[-109.35, -27.1]],
  "Hawaiian chain": [[-159.5, 22.05], [-158, 21.45], [-157, 21.13], [-156.3, 20.8], [-161.9, 23.06], [-164.7, 23.57], [-166.2, 23.75], [-171.7, 25.77], [-177.37, 28.2]],
  "Santa Cruz Islands": [[166, -10.7]],
  "Loyalty Islands": [[167.9, -21], [167.3, -20.8]],
  "Norfolk and Lord Howe": [[167.95, -29.03], [159.08, -31.55]],
  "Kermadec and Chatham Islands": [[-177.9, -29.27], [-176.5, -43.9]],
  "Fiji's Lau group": [[-178.8, -17.3], [-178.8, -18.7]]
};
for (const pts of Object.values(ISLANDS))
  for (const c of pts) {
    const ring = geoCircle().center(c).radius(0.6).precision(30)().coordinates[0];
    add("Oceania", [[ring.slice().reverse()]]);   // turned to polygon-clipping's winding, like the rest
  }
// d3-geo reads a ring's winding to tell inside from outside: a polygon that comes out covering more than
// half the sphere is wound the wrong way, so turn its rings round.
const round = (r) => r.map((p) => [Math.round(p[0] * 10) / 10, Math.round(p[1] * 10) / 10]);
const out = { continents: {} };
for (const [k, list] of Object.entries(pieces)) {
  const u = pc.union(...list.map((p) => [p]));
  out.continents[k] = u.map((poly) => {
    let q = poly.map(round);
    if (geoArea({ type: "Polygon", coordinates: q }) > 2 * Math.PI) q = q.map((ring) => ring.slice().reverse());
    return q;
  });
}
const ant = world.objects.countries.geometries.filter((g) => g.properties.name === "Antarctica");
out.antarctica = feature(world, ant[0]).geometry.coordinates.concat(other).map((poly) => poly.map(round));   // with other land on no continent
out.borders = mesh(world, world.objects.countries, (a, b) => a !== b).coordinates.map(round);
fs.writeFileSync(process.argv[3], "// Generated by tools/globe_data.mjs (see there): Natural Earth land joined into the site's six continents.\nwindow.GLOBE = " + JSON.stringify(out) + ";\n");
console.log(Object.fromEntries(Object.entries(out.continents).map(([k, v]) => [k, v.length + " pieces"])));
