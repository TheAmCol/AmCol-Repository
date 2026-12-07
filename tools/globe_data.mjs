// Builds globe-data.js for the Schools page globe: the site's six continents as land masses,
// drawn by geography rather than by country, plus faint country borders.
//   node tools/globe_data.mjs <node_modules with world-atlas, topojson-client, world-countries, polygon-clipping> globe-data.js
// Countries (Natural Earth via world-atlas 110m) start on their region's continent (world-countries), then:
//   - Russia and Kazakhstan are cut at the Urals and the Ural River: the west is Europe, the east Asia;
//   - Egypt's Sinai is Asia; Turkish Thrace is Europe; Cyprus is Asia;
//   - French Guiana is South America; Hawaii is Oceania; New Guinea (with the Aru Islands) is Oceania;
//   - Mexico and the Caribbean are North America, except Trinidad and Tobago, Aruba, Bonaire and Curaçao,
//     which sit on the South American shelf; Central America goes with South America.
// Each continent's pieces are then joined, so its land shows no inner borders.
import fs from "fs";
import { createRequire } from "module";
const NM = process.argv[2], require = createRequire(NM + "/");
const { feature, mesh } = require("topojson-client");
const pc = require("polygon-clipping");
const { geoArea } = await import(NM + "/d3-geo/dist/d3-geo.mjs");
const world = JSON.parse(fs.readFileSync(NM + "/world-atlas/countries-110m.json"));
const countries = JSON.parse(fs.readFileSync(NM + "/world-countries/countries.json"));
const byNum = {}, byName = {};
for (const c of countries) { if (c.ccn3) byNum[c.ccn3] = c; byName[c.name.common] = c; }

const SCA = "South & Central America", NA = "North America";
function regionOf(c) {
  if (!c) return null;
  if (c.cca3 === "MEX") return NA;
  if (c.cca3 === "CYP") return "Asia";
  if (["Europe", "Africa", "Asia", "Oceania"].includes(c.region)) return c.region;
  if (["TTO", "ABW", "BES", "CUW"].includes(c.cca3)) return SCA;   // on the South American shelf
  if (c.region === "Americas") return ["Central America", "South America"].includes(c.subregion) ? SCA : NA;
  return null;
}
const FIX = { "Kosovo": "Europe", "N. Cyprus": "Asia", "Somaliland": "Africa", "W. Sahara": "Africa", "Fr. S. Antarctic Lands": null };

// Asia's side of the Urals, the Ural River and the Caspian (lon, lat), closed round by the east and the pole
const EAST_OF_URALS = [[[68, 89], [66.6, 69.5], [65, 67.5], [61, 64.5], [59.6, 61.5], [59.2, 58.5], [59.6, 55.5], [58.8, 53.2],
  [58, 51.6], [55.5, 51.2], [53, 51.3], [51.6, 50.6], [51.8, 48.8], [51.6, 47.2], [52.5, 44], [53, 40], [180, 40], [180, 89], [68, 89]]];
const SINAI = [[[32.32, 31.9], [32.34, 31.2], [32.56, 30.2], [32.55, 29.9], [33.1, 28.4], [34.2, 27.3], [36, 27.3], [36, 32.5], [32.32, 31.9]]];
const THRACE = [[[24, 43], [29.05, 41.3], [28.9, 40.95], [26.65, 40.35], [26.1, 39.9], [24, 39.9], [24, 43]]];

function centre(poly) { const r = poly[0]; let x = 0, y = 0; r.forEach((p) => { x += p[0]; y += p[1]; }); return [x / r.length, y / r.length]; }
const pieces = {};   // continent -> list of polygons
const add = (cont, multi) => { if (cont) for (const p of multi) (pieces[cont] = pieces[cont] || []).push(p); };

for (const g of world.objects.countries.geometries) {
  const name = g.properties.name;
  if (name === "Antarctica") continue;
  const base = name in FIX ? FIX[name] : regionOf(byNum[g.id] || byName[name]);
  const geom = feature(world, g).geometry;
  const polys = geom.type === "Polygon" ? [geom.coordinates] : geom.coordinates;
  for (let poly of polys) {
    const ls = poly[0].map((p) => p[0]);
    if (Math.max(...ls) - Math.min(...ls) > 180) poly = poly.map((r) => r.map((p) => [p[0] < 0 ? p[0] + 360 : p[0], p[1]]));
    const [x, y] = centre(poly);
    const lons = poly[0].map((p) => p[0]);
    if (name === "Russia" || name === "Kazakhstan") {
      if (Math.min(...lons) < 0 || Math.min(...lons) > 70) { add("Asia", [poly]); continue; }   // the far east, across the date line
      if (Math.max(...lons) < 55) { add("Europe", [poly]); continue; }                       // Kaliningrad, Crimea, the Arctic islands
      add("Asia", pc.intersection([poly], EAST_OF_URALS)); add("Europe", pc.difference([poly], EAST_OF_URALS)); continue;
    }
    if (name === "Egypt") { add("Asia", pc.intersection([poly], SINAI)); add("Africa", pc.difference([poly], SINAI)); continue; }
    if (name === "Turkey") { add("Europe", pc.intersection([poly], THRACE)); add("Asia", pc.difference([poly], THRACE)); continue; }
    if (name === "France" && y < 10) { add(SCA, [poly]); continue; }                              // French Guiana
    if (name === "United States of America" && y < 25 && x < -150) { add("Oceania", [poly]); continue; }   // Hawaii
    if (name === "Indonesia" && x > 133) { add("Oceania", [poly]); continue; }                   // western New Guinea, Aru
    add(base, [poly]);
  }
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
out.antarctica = feature(world, ant[0]).geometry.coordinates.map((poly) => poly.map(round));
out.borders = mesh(world, world.objects.countries, (a, b) => a !== b).coordinates.map(round);
fs.writeFileSync(process.argv[3], "// Generated by tools/globe_data.mjs (see there): Natural Earth land joined into the site's six continents.\nwindow.GLOBE = " + JSON.stringify(out) + ";\n");
console.log(Object.fromEntries(Object.entries(out.continents).map(([k, v]) => [k, v.length + " pieces"])));
