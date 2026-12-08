// Builds globe-data.js for the Schools page globe: the site's six continents as land masses,
// drawn by geography rather than by country, plus faint country borders.
//   node tools/globe_data.mjs <node_modules with world-atlas, topojson-client, world-countries, polygon-clipping> globe-data.js
// Countries (Natural Earth via world-atlas 110m) start on their region's continent (world-countries), then:
//   - Russia and Kazakhstan are cut at the Urals and the Ural River: the west is Europe, the east Asia;
//   - Egypt's Sinai is Asia; Turkish Thrace is Europe; Cyprus is Asia;
//   - French Guiana is South America; Hawaii is Oceania; New Guinea (with the Aru Islands) is Oceania;
//   - small islands missing from the 110m map are added from the 1:10m map, in their true shapes (continentOf below);
//   - Mexico, Central America (to the Panama–Colombia border) and the Caribbean are North America,
//     except Trinidad and Tobago, Aruba, Bonaire and Curaçao, which sit on the South American shelf.
// Each continent's pieces are then joined, so its land shows no inner borders.
import fs from "fs";
import { createRequire } from "module";
const NM = process.argv[2], require = createRequire(NM + "/");
const { feature, mesh } = require("topojson-client");
const pc = require("polygon-clipping");
const { geoArea, geoContains } = await import(NM + "/d3-geo/dist/d3-geo.mjs");
const { presimplify, simplify } = require("topojson-simplify");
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
// Island groups drawn from the 10m map rather than the coarse 110m one, so all the Pacific islands match.
const DETAILED = ["Fiji", "Vanuatu", "Solomon Is.", "New Caledonia"];
const other = [], islands = {};   // islands: kept apart from the union, which they do not touch
const pieces = {};   // continent -> list of polygons
const add = (cont, multi) => { if (cont) for (const p of multi) { (pieces[cont] = pieces[cont] || []).push(p); if (cur) (byCountry[cont + "|" + cur] = byCountry[cont + "|" + cur] || []).push(p); } };
// Each country's share of each continent too ("Europe|RUS"), for the Schools page to tint where a school's thinkers worked.
const byCountry = {}, names = {};
let cur = null;   // the country being added
const islandOnly = {}, all10 = {};
const codeOf = (g, name) => { const c = byNum[g.id] || byName[name]; return c ? c.cca3 : ({ "Kosovo": "XKX", "N. Cyprus": "CYP", "Somaliland": "SOM" })[name] || null; };

for (const g of world.objects.countries.geometries) {
  const name = g.properties.name;
  if (name === "Antarctica") continue;
  const base = name in FIX ? FIX[name] : regionOf(byNum[g.id] || byName[name]);
  if (!base) console.log("no continent:", name);
  cur = codeOf(g, name); if (cur && byNum[g.id]) names[cur] = byNum[g.id].name.common;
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
    if (name === "United States of America" && y < 25 && x < -150) continue;   // Hawaii: from the 10m map below
    if (DETAILED.includes(name)) continue;                                   // so are the Pacific island nations
    if (name === "Papua New Guinea" && x > 146.5) continue;                  // and New Guinea's offshore islands
    if (name === "Indonesia" && x > 133) { add("Oceania", [poly]); continue; }                   // western New Guinea, Aru
    if (!base) { other.push(poly); continue; }   // land on no continent (the Kerguelen Islands): drawn, not chosen
    add(base, [poly]);
  }
}
// Islands too small for the 110m map, all round the world: their true outlines from Natural Earth's 1:10m
// countries, lightly simplified, put on a continent by the same rules (see continentOf below). Islands within
// about 30 km of land already drawn are left out unless larger than about 200 km² (Euboea stays): coastal islets
// would only add weight at this size.
function inside(ring, x, y) {   // point in a lon/lat ring, planar
  let c = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
}
// x is the island's centre longitude, -180..180 (x360 the same, 0..360); "other" means no continent.
function continentOf(name, base, x, y) {
  const x360 = x < 0 ? x + 360 : x;
  switch (name) {
    case "Russia": case "Kazakhstan":
      if (y > 70 && x > 0 && x < 70) return "Europe";                                        // Novaya Zemlya, Franz Josef Land
      return inside(EAST_OF_URALS[0], x360, y) ? "Asia" : "Europe";                           // the Kurils, Commanders, Sakhalin's islets
    case "Egypt": return inside(SINAI[0], x, y) ? "Asia" : "Africa";
    case "Turkey": return x < 29 && y > 40 ? "Europe" : "Asia";                               // Gökçeada with Thrace
    case "France":
      if (x < -100) return NA;                                                                 // Clipperton
      if (x < -50 && y < 10) return SCA;                                                       // French Guiana
      if (x < -50) return NA;                                                                  // Guadeloupe, Martinique
      if (x > 30 && y < 0) return "Africa";                                                    // Réunion, Mayotte
      return "Europe";
    case "Netherlands": return x < -67 ? SCA : x < -50 ? NA : "Europe";                       // Bonaire; Saba and St Eustatius
    case "Spain": return y < 30 ? "Africa" : "Europe";                                         // the Canaries
    case "Portugal": return y < 34 ? "Africa" : "Europe";                                      // Madeira (the Azores stay Europe)
    case "Norway": return y < 0 ? "other" : "Europe";                                          // Bouvet Island
    case "Colombia": return y > 11.5 && x < -78 ? NA : SCA;                                    // San Andrés and Providencia
    case "Venezuela": return y > 14 ? NA : SCA;                                                // Aves Island
    case "United States of America": return x < -150 && y < 30 ? "Oceania" : NA;               // the Hawaiian chain to Kure
    case "U.S. Minor Outlying Is.": return x < -150 || x > 150 ? "Oceania" : NA;              // Midway, Wake, Johnston, the Line Islands; Navassa
    case "Chile": return x < -100 ? "Oceania" : SCA;                                           // Easter Island, Salas y Gómez
    case "Indonesia": return x > 130 && y < 0 ? "Oceania" : "Asia";                           // New Guinea's islands
    case "Australia": return x < 100 ? "other" : "Oceania";                                    // Heard and McDonald
    case "Indian Ocean Ter.": return "Asia";                                                   // Christmas and Cocos, off Java
    case "Coral Sea Is.": return "Oceania";
    case "Clipperton I.": return NA;
    case "Spratly Is.": case "Scarborough Reef": return "Asia";
    case "Bajo Nuevo Bank": case "Serranilla Bank": return NA;
  }
  return base || "other";
}
{
  const w10 = JSON.parse(fs.readFileSync(NM + "/world-atlas/countries-10m.json"));
  const small = simplify(presimplify(w10), 1e-3);
  const land110 = { type: "MultiPolygon", coordinates: [].concat(...Object.values(pieces)).filter((p) => p[0].every((q) => q[0] <= 180))
    .map((p) => { const q = p.map((r) => r.slice().reverse()); return geoArea({ type: "Polygon", coordinates: q }) > 2 * Math.PI ? p : q; }) };   // d3's winding
  const nearLand = (x, y) => [[0, 0], [.3, 0], [-.3, 0], [0, .3], [0, -.3], [.2, .2], [-.2, .2], [.2, -.2], [-.2, -.2]]
    .some(([dx, dy]) => geoContains(land110, [((x + dx + 540) % 360) - 180, y + dy]));
  const count = {};
  for (const g of small.objects.countries.geometries) {
    const name = g.properties.name;
    if (name === "Antarctica") continue;
    const base = name in FIX ? FIX[name] : regionOf(byNum[g.id] || byName[name]);
    const geom = feature(small, g).geometry;
    if (!geom) continue;
    const polys = geom.type === "Polygon" ? [geom.coordinates] : geom.coordinates;
    { const code = codeOf(g, name); if (code && base) all10[code] = { base, polys, name: (byNum[g.id] || {}).name }; }
    for (let poly of polys) {
      if (poly[0].length < 4) continue;
      const ls = poly[0].map((q) => q[0]);
      if (poly[0].length > 50 && ls.some((l) => Math.abs(l) === 180)) continue;               // a mainland's piece cut at the date line
      if (Math.max(...ls) - Math.min(...ls) > 180) poly = poly.map((r) => r.map((q) => [q[0] < 0 ? q[0] + 360 : q[0], q[1]]));
      let [x, y] = centre(poly); if (x > 180) x -= 360;
      if (y < -60) continue;                                                                   // Antarctica's own islands
      const ring = poly[0], step = Math.max(1, Math.floor(ring.length / 24));
      const pts = ring.filter((_, k) => k % step === 0).map(([a, b]) => [a > 180 ? a - 360 : a, b]);
      const drawn = pts.filter((q) => geoContains(land110, q)).length;
      if (geoContains(land110, [x, y]) || drawn > pts.length / 4) continue;                    // already drawn (or a mainland)
      if (nearLand(x, y) && geoArea({ type: "Polygon", coordinates: poly }) < 5e-6) continue;  // a coastal islet under ~200 km²
      const cont = continentOf(name, base, x, y);
      const q = poly.map((r) => r.map((p) => [Math.round(p[0] * 100) / 100, Math.round(p[1] * 100) / 100])
        .filter((p, k, a) => k === 0 || p[0] !== a[k - 1][0] || p[1] !== a[k - 1][1])).filter((r) => r.length >= 4);
      if (!q.length) continue;
      if (cont === "other") console.log("  on no continent:", name, x.toFixed(1), y.toFixed(1));
      if (cont === "other") other.push(q); else {
        (islands[cont] = islands[cont] || []).push(q);
        // a country's islands are kept for tinting only where it has no land on the coarse map (Singapore, the Pacific states)
        const code = codeOf(g, name), key = cont + "|" + code;
        if (code && (!byCountry[key] || islandOnly[key])) { (byCountry[key] = byCountry[key] || []).push(q); islandOnly[key] = 1; }
        if (code && !names[code] && byNum[g.id]) names[code] = byNum[g.id].name.common;
      }
      count[cont] = (count[cont] || 0) + 1;
    }
  }
  console.log("small islands added:", count);
  // countries with no shape of their own at this scale (Singapore inside Malaysia's coarse outline, Malta, the microstates):
  // their 1:10m outlines, for tinting only
  const have = new Set(Object.keys(byCountry).map((k) => k.split("|")[1]));
  for (const [code, { base, polys, name }] of Object.entries(all10)) {
    if (have.has(code)) continue;
    const q = polys.map((poly) => poly.map((r) => r.map((p) => [Math.round(p[0] * 100) / 100, Math.round(p[1] * 100) / 100]))).filter((p) => p[0].length >= 4);
    if (q.length) { byCountry[base + "|" + code] = q; if (name) names[code] = name.common; }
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
// The small islands keep the 10m map's own winding, already d3's; still, turn any that came out inside out.
for (const [k, list] of Object.entries(islands))
  for (const poly of list) {
    const q = geoArea({ type: "Polygon", coordinates: poly }) > 2 * Math.PI ? poly.map((r) => r.slice().reverse()) : poly;
    out.continents[k].push(q);
  }
// countries: each one's pieces on each continent, joined, wound as d3 wants
out.countries = {};
for (const [k, list] of Object.entries(byCountry)) {
  const u = pc.union(...list.map((p) => [p]));
  out.countries[k] = u.map((poly) => {
    let q = poly.map(round).filter((r) => r.length >= 4);
    if (q.length && geoArea({ type: "Polygon", coordinates: q }) > 2 * Math.PI) q = q.map((ring) => ring.slice().reverse());
    return q;
  }).filter((q) => q.length);
}
out.names = names;
const ant = world.objects.countries.geometries.filter((g) => g.properties.name === "Antarctica");
out.antarctica = feature(world, ant[0]).geometry.coordinates.map((poly) => poly.map(round)).concat(other);   // with other land on no continent
out.borders = mesh(world, world.objects.countries, (a, b) => a !== b).coordinates.map(round);
fs.writeFileSync(process.argv[3], "// Generated by tools/globe_data.mjs (see there): Natural Earth land joined into the site's six continents.\nwindow.GLOBE = " + JSON.stringify(out) + ";\n");
console.log(Object.fromEntries(Object.entries(out.continents).map(([k, v]) => [k, v.length + " pieces"])));
