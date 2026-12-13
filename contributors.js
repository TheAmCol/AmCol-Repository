/*
  THE CONTRIBUTORS
  ----------------
  The portraits on the home page, the pins on the map, and each person's page
  all come from this list, in this order.

    id       short name used in links, e.g. person.html?id=burke
    name     full name as shown
    born     year of birth (negative for BC, e.g. -106 for 106 BC; leave out if not published, and they sort last)
    died     year of death (leave out for the living)
    approx   true when the dates are approximate (shown as "c.")
    society  where they lived and worked
    place    birthplace as shown on their page and the map
    lat/lon  birthplace coordinates for the map pin
    search   optional: the word used to find their readings (defaults to last name)
    placeLabel optional: replaces "Born" when the place is where they grew up, not their birthplace
    short    optional: the name used in sentences on their page (defaults to the search word)
    image    the painted portrait in images/painted/ (see the README)
*/

window.CONTRIBUTORS = [
  { id: "confucius",    name: "Confucius",               born: -551, died: -479, approx: true, society: "State of Lu, Zhou China",        place: "Zou, State of Lu (near Qufu)",        lat: 35.597, lon: 116.991 },
  { id: "socrates",     name: "Socrates",                born: -470, died: -399, approx: true, society: "Athens",                         place: "Athens, Greece",                      lat: 37.984, lon: 23.728 },
  { id: "plato",        name: "Plato",                   born: -428, died: -348, approx: true, society: "Athens",                         place: "Athens, Greece",                      lat: 37.984, lon: 23.728 },
  { id: "aristotle",    name: "Aristotle",               born: -384, died: -322, society: "Macedonia and Athens",                         place: "Stagira, Chalcidice",                 lat: 40.531, lon: 23.752 },
  { id: "mencius",      name: "Mencius",                 born: -372, died: -289, approx: true, society: "Zou, Qi, and Wei, Warring States China", place: "Zou (near Zoucheng, Shandong)",   lat: 35.405, lon: 116.973 },
  { id: "cato-elder",   name: "Cato the Elder",          born: -234, died: -149, society: "Roman Republic",                               place: "Tusculum, Latium",                    lat: 41.797, lon: 12.709, search: "Cato the Elder" },
  { id: "cicero",       name: "Cicero",                  born: -106, died: -43,  society: "Roman Republic",                               place: "Arpinum, Latium",                     lat: 41.648, lon: 13.611 },
  { id: "cato-younger", name: "Cato the Younger",        born: -95,  died: -46,  society: "Roman Republic",                               place: "Rome",                                lat: 41.893, lon: 12.483, search: "Cato the Younger" },
  { id: "augustine",   name: "Saint Augustine of Hippo", born: 354, died: 430, society: "Roman North Africa and Italy",            place: "Thagaste, Numidia (Souk Ahras, Algeria)", lat: 36.286, lon: 7.951, search: "Augustine", short: "Augustine" },
  { id: "aquinas",    name: "Saint Thomas Aquinas",    born: 1225, died: 1274, society: "Italy and France",                  place: "Roccasecca, Kingdom of Sicily",       lat: 41.553, lon: 13.667, search: "Aquinas" },
  { id: "leibniz",    name: "Gottfried Wilhelm Leibniz",born: 1646, died: 1716, society: "Germany",                           place: "Leipzig, Saxony",                     lat: 51.340, lon: 12.375 },
  { id: "burke",       name: "Edmund Burke",            born: 1729, died: 1797, society: "Ireland and Great Britain",               place: "Dublin, Ireland",                     lat: 53.347, lon: -6.260 },
  { id: "cassius-clay", name: "Cassius Marcellus Clay",  born: 1810, died: 1903, society: "United States (Kentucky)",                place: "White Hall, Madison County, Kentucky", lat: 37.795, lon: -84.338, search: "Cassius", short: "Clay" },
  { id: "macdonald",   name: "Sir John A. Macdonald",   born: 1815, died: 1891, society: "Upper Canada and the Dominion of Canada", place: "Glasgow, Scotland",                   lat: 55.861, lon: -4.251 },
  { id: "coolidge",    name: "Calvin Coolidge",         born: 1872, died: 1933, society: "United States (Vermont and Massachusetts)", place: "Plymouth Notch, Vermont",            lat: 43.535, lon: -72.739 },
  { id: "carlyle",     name: "Thomas Carlyle",          born: 1795, died: 1881, society: "Scotland and Victorian Britain",          place: "Ecclefechan, Dumfriesshire, Scotland", lat: 55.059, lon: -3.266 },
  { id: "newman",      name: "Cardinal John Henry Newman",       born: 1801, died: 1890, society: "England (Oxford and Birmingham)",         place: "City of London, England",             lat: 51.515, lon: -0.085 },
  { id: "heidegger",  name: "Martin Heidegger",        born: 1889, died: 1976, society: "Germany",                           place: "Meßkirch, Baden",                     lat: 47.993, lon: 9.112 },
  { id: "jung-edgar", name: "Edgar Julius Jung",       born: 1894, died: 1934, society: "Germany",                           place: "Ludwigshafen am Rhein, Bavarian Palatinate",lat: 49.477, lon: 8.445, search: "Edgar Jung" },
  { id: "kuehnelt-leddihn", name: "Erik von Kuehnelt-Leddihn", born: 1909, died: 1999, society: "Austria and the United States",    place: "Tobelbad, Styria, Austria",           lat: 46.996, lon: 15.330, search: "Kuehnelt-Leddihn" },
  { id: "huntington", name: "Samuel P. Huntington",    born: 1927, died: 2008, society: "United States",                     place: "New York City",                       lat: 40.713, lon: -74.006 },
  { id: "wilson-james-q",name: "James Q. Wilson",         born: 1931, died: 2012, society: "United States",                     place: "Denver, Colorado",                    lat: 39.739, lon: -104.990, search: "James Q. Wilson" },
  { id: "finnis",     name: "John Finnis",             born: 1940,             society: "Australia, England, and the United States",place: "Adelaide, South Australia",           lat: -34.929, lon: 138.601 },
  { id: "gingrich",    name: "Newt Gingrich",           born: 1943,             society: "United States",                                  place: "Harrisburg, Pennsylvania",       lat: 40.264, lon: -76.884 },
  { id: "madison",     name: "James Madison",           born: 1751, died: 1836, society: "Virginia and the early United States",    place: "Port Conway, Virginia",               lat: 38.180, lon: -77.180 },
  { id: "hamilton",    name: "Alexander Hamilton",      born: 1755, died: 1804, approx: true, society: "British West Indies and the early United States", place: "Charlestown, Nevis",       lat: 17.138, lon: -62.624 },
  { id: "maistre",     name: "Count Joseph de Maistre",       born: 1753, died: 1821, society: "Savoy, Kingdom of Sardinia",              place: "Chambéry, Savoy",                     lat: 45.564, lon: 5.917, search: "Maistre" },
  { id: "peel",         name: "Sir Robert Peel",             born: 1788, died: 1850, society: "Great Britain",                                  place: "Bury, Lancashire",               lat: 53.593, lon: -2.298 },
  { id: "alaman",       name: "Lucas Alamán",            born: 1792, died: 1853, society: "New Spain and Mexico",                           place: "Guanajuato, New Spain",          lat: 21.019, lon: -101.257, search: "Alamán" },
  { id: "disraeli",    name: "Benjamin Disraeli, Earl of Beaconsfield",       born: 1804, died: 1881, society: "Great Britain",                           place: "Bloomsbury, London",                  lat: 51.522, lon: -0.122, search: "Disraeli" },
  { id: "tocqueville", name: "Count Alexis de Tocqueville",   born: 1805, died: 1859, society: "France",                                  place: "Paris, France",                       lat: 48.857, lon: 2.352 },
  { id: "bismarck",     name: "Prince Otto von Bismarck",       born: 1815, died: 1898, society: "Prussia and the German Empire",                  place: "Schönhausen, Prussia",           lat: 52.582, lon: 12.039 },
  { id: "dostoevsky",   name: "Fyodor Dostoevsky",       born: 1821, died: 1881, society: "Russian Empire",                                 place: "Moscow, Russia",                 lat: 55.756, lon: 37.617 },
  { id: "stephen",     name: "Sir James Fitzjames Stephen", born: 1829, died: 1894, society: "Victorian England",                       place: "Kensington, London",                  lat: 51.499, lon: -0.193 },
  { id: "roosevelt",   name: "Theodore Roosevelt",      born: 1858, died: 1919, society: "United States",                           place: "New York City",                       lat: 40.739, lon: -73.990 },
  { id: "santayana",   name: "George Santayana",        born: 1863, died: 1952, society: "Spain, the United States, and Italy",      place: "Madrid, Spain",                       lat: 40.417, lon: -3.704 },
  { id: "babbitt",     name: "Irving Babbitt",          born: 1865, died: 1933, society: "United States",                           place: "Dayton, Ohio",                        lat: 39.759, lon: -84.192 },
  { id: "liang-qichao", name: "Liang Qichao",            born: 1873, died: 1929, society: "Qing China, Japan, and the Republic of China",    place: "Xinhui, Guangdong",              lat: 22.459, lon: 113.032 },
  { id: "frost",       name: "Robert Frost",            born: 1874, died: 1963, society: "United States (New England)",             place: "San Francisco, California",           lat: 37.775, lon: -122.419 },
  { id: "chesterton",  name: "G. K. Chesterton",        born: 1874, died: 1936, society: "England",                                 place: "Kensington, London",                  lat: 51.499, lon: -0.193 },
  { id: "chiang-kai-shek", name: "Chiang Kai-shek",      born: 1887, died: 1975, society: "Republic of China, on the mainland and in Taiwan", place: "Xikou, Fenghua, Zhejiang",  lat: 29.663, lon: 121.237, search: "Chiang" },
  { id: "schmitt",      name: "Carl Schmitt",            born: 1888, died: 1985, society: "Germany",                                        place: "Plettenberg, Westphalia",        lat: 51.210, lon: 7.872 },
  { id: "eliot",       name: "T. S. Eliot",             born: 1888, died: 1965, society: "United States and England",              place: "St. Louis, Missouri",                 lat: 38.627, lon: -90.199 },
  { id: "taft",        name: "Robert A. Taft",          born: 1889, died: 1953, society: "United States (Ohio)",                    place: "Cincinnati, Ohio",                    lat: 39.103, lon: -84.512 },
  { id: "chen-yinke",   name: "Chen Yinke",              born: 1890, died: 1969, society: "China",                                          place: "Changsha, Hunan",                lat: 28.228, lon: 112.939 },
  { id: "junger",       name: "Ernst Jünger",            born: 1895, died: 1998, society: "Germany",                                        place: "Heidelberg, Baden",              lat: 49.398, lon: 8.672, search: "Jünger" },
  { id: "lewis",       name: "C. S. Lewis",             born: 1898, died: 1963, society: "Ireland and England",                     place: "Belfast, Ireland (now Northern Ireland)", lat: 54.597, lon: -5.930 },
  { id: "strauss",      name: "Leo Strauss",             born: 1899, died: 1973, society: "Germany and the United States",                  place: "Kirchhain, Hesse, Germany",      lat: 50.817, lon: 8.927 },
  { id: "voegelin",    name: "Eric Voegelin",           born: 1901, died: 1985, society: "Germany, Austria, and the United States",  place: "Cologne, Germany",                    lat: 50.938, lon: 6.960 },
  { id: "oakeshott",   name: "Michael Oakeshott",       born: 1901, died: 1990, society: "England",                                 place: "Chelsfield, Kent",                    lat: 51.357, lon: 0.131 },
  { id: "burnham",     name: "James Burnham",           born: 1905, died: 1987, society: "United States",                           place: "Chicago, Illinois",                   lat: 41.878, lon: -87.630 },
  { id: "goldwater",   name: "Barry Goldwater",         born: 1909, died: 1998, society: "United States (Arizona)",                 place: "Phoenix, Arizona Territory",          lat: 33.448, lon: -112.074 },
  { id: "meyer",       name: "Frank S. Meyer",          born: 1909, died: 1972, society: "United States",                           place: "Newark, New Jersey",                  lat: 40.736, lon: -74.172 },
  { id: "weaver",      name: "Richard M. Weaver",       born: 1910, died: 1963, society: "United States (the South)",               place: "Asheville, North Carolina",           lat: 35.595, lon: -82.551 },
  { id: "reagan",      name: "Ronald Reagan",           born: 1911, died: 2004, society: "United States",                           place: "Tampico, Illinois",                   lat: 41.630, lon: -89.786 },
  { id: "powell",       name: "Enoch Powell",            born: 1912, died: 1998, society: "Great Britain",                                  place: "Stechford, Birmingham",          lat: 52.484, lon: -1.808 },
  { id: "gomez-davila", name: "Nicolás Gómez Dávila",    born: 1913, died: 1994, society: "Colombia",                                       place: "Bogotá, Colombia",               lat: 4.711, lon: -74.072, search: "Gómez Dávila" },
  { id: "kristol",      name: "Irving Kristol",          born: 1920, died: 2009, society: "United States",                                  place: "Brooklyn, New York",             lat: 40.678, lon: -73.944 },
  { id: "nisbet",      name: "Robert Nisbet",           born: 1913, died: 1996, society: "United States",                           place: "Los Angeles, California",             lat: 34.052, lon: -118.244 },
  { id: "viereck",     name: "Peter Viereck",           born: 1916, died: 2006, society: "United States",                           place: "New York City",                       lat: 40.739, lon: -73.990 },
  { id: "jacobs",      name: "Jane Jacobs",             born: 1916, died: 2006, society: "United States and Canada",                place: "Scranton, Pennsylvania",              lat: 41.409, lon: -75.662 },
  { id: "kirk",        name: "Russell Kirk",            born: 1918, died: 1994, society: "United States (Michigan)",                place: "Plymouth, Michigan",                  lat: 42.371, lon: -83.470 },
  { id: "schlafly",     name: "Phyllis Schlafly",        born: 1924, died: 2016, society: "United States",                                  place: "St. Louis, Missouri",            lat: 38.627, lon: -90.199 },
  { id: "thatcher",     name: "Margaret Thatcher, Baroness Thatcher",       born: 1925, died: 2013, society: "United Kingdom",                                 place: "Grantham, Lincolnshire",         lat: 52.912, lon: -0.642 },
  { id: "kirkpatrick",  name: "Jeane Kirkpatrick",       born: 1926, died: 2006, society: "United States",                                  place: "Duncan, Oklahoma",               lat: 34.502, lon: -97.958 },
  { id: "moynihan",     name: "Daniel Patrick Moynihan", born: 1927, died: 2003, society: "United States",                                  place: "Tulsa, Oklahoma",                lat: 36.154, lon: -95.993 },
  { id: "buckley",     name: "William F. Buckley Jr.",  born: 1925, died: 2008, society: "United States (New York and Connecticut)", place: "New York City",                     lat: 40.739, lon: -73.990, search: "Buckley" },
  { id: "getatchew-haile", name: "Getatchew Haile",     born: 1931, died: 2021, society: "Ethiopia and the United States",          place: "Tute, Shenkora, Shewa, Ethiopia",     lat: 9.000, lon: 39.400, search: "Getatchew", short: "Getatchew" },
  { id: "lee-kuan-yew", name: "Lee Kuan Yew",            born: 1923, died: 2015, society: "Singapore",                                      place: "Singapore, Straits Settlements", lat: 1.290, lon: 103.852, search: "Lee Kuan Yew" },
  { id: "mcdonald",    name: "Forrest McDonald",        born: 1927, died: 2016, society: "United States (Texas and Alabama)",       place: "Orange, Texas",                       lat: 30.093, lon: -93.736 },
  { id: "oconnor",      name: "Sandra Day O’Connor",   born: 1930, died: 2023, society: "United States",                                  place: "El Paso, Texas",                 lat: 31.759, lon: -106.487, search: "Sandra Day O'Connor" },
  { id: "sowell",       name: "Thomas Sowell",           born: 1930,             society: "United States",                                  place: "Gastonia, North Carolina",       lat: 35.262, lon: -81.187, search: "Sowell" },
  { id: "bradford",    name: "M. E. Bradford",          born: 1934, died: 1993, society: "United States (Texas)",                   place: "Fort Worth, Texas",                   lat: 32.755, lon: -97.331 },
  { id: "scalia",       name: "Antonin Scalia",          born: 1936, died: 2016, society: "United States",                                  place: "Trenton, New Jersey",            lat: 40.217, lon: -74.743 },
  { id: "buchanan",    name: "Pat Buchanan",            born: 1938,             society: "United States",                           place: "Washington, D.C.",                    lat: 38.907, lon: -77.037 },
  { id: "gottfried",   name: "Paul Gottfried",          born: 1941,             society: "United States",                           place: "The Bronx, New York City",            lat: 40.845, lon: -73.865 },
  { id: "scruton",     name: "Sir Roger Scruton",           born: 1944, died: 2020, society: "England",                                 place: "Buslingthorpe, Lincolnshire",         lat: 53.357, lon: -0.398 },
  { id: "xiao-gongqin", name: "Xiao Gongqin",            born: 1945,             society: "China (Shanghai)",                               place: "Xi'an, Shaanxi",                 lat: 34.341, lon: 108.940 },
  { id: "francis",     name: "Samuel T. Francis",       born: 1947, died: 2005, society: "United States",                           place: "Chattanooga, Tennessee",              lat: 35.046, lon: -85.309 },
  { id: "clarence-thomas", name: "Clarence Thomas",      born: 1948,             society: "United States",                                  place: "Pin Point, Georgia",             lat: 31.987, lon: -81.071, search: "Clarence Thomas" },
  { id: "cather",      name: "Willa Cather",            born: 1873, died: 1947, society: "United States (Nebraska and New York)",   place: "Back Creek Valley (now Gore), Virginia", lat: 39.268, lon: -78.324 },
  { id: "blainey",     name: "Geoffrey Blainey",        born: 1930,             society: "Australia",                               place: "Melbourne, Victoria",                 lat: -37.814, lon: 144.963 },
  { id: "charlie-kirk", name: "Charlie Kirk",           born: 1993, died: 2025, society: "United States",                           place: "Arlington Heights, Illinois",         lat: 42.088, lon: -87.980, search: "Charlie Kirk", short: "Kirk" },
  { id: "mishima",     name: "Yukio Mishima",           born: 1925, died: 1970, society: "Japan",                                   place: "Yotsuya, Tokyo, Japan",               lat: 35.688, lon: 139.729 },
  { id: "horn",        name: "Trent Horn",              born: 1985,             society: "United States",                           place: "San Diego, California",               lat: 32.716, lon: -117.161, search: "Trent Horn", short: "Horn" },
  { id: "will",        name: "George F. Will",          born: 1941,             society: "United States",                           place: "Champaign, Illinois",                 lat: 40.116, lon: -88.243, search: "George Will", short: "Will" },
  { id: "sobran",      name: "Joseph Sobran",           born: 1946, died: 2010, society: "United States",                           place: "Ypsilanti, Michigan",                 lat: 42.241, lon: -83.613 },
  { id: "ryn",         name: "Claes G. Ryn",            born: 1943,             society: "Sweden and the United States",            place: "Norrköping, Sweden",                  lat: 58.588, lon: 16.192, search: "Ryn" },
  { id: "hamann",      name: "Johann Georg Hamann",     born: 1730, died: 1788, society: "Prussia",                                 place: "Königsberg, Prussia",                 lat: 54.710, lon: 20.511 },
  { id: "herder",      name: "Johann Gottfried Herder", born: 1744, died: 1803, society: "Prussia, Livonia, and Weimar",            place: "Mohrungen, East Prussia",             lat: 53.917, lon: 19.929 },
  { id: "spengler",    name: "Oswald Spengler",         born: 1880, died: 1936, society: "Germany",                                 place: "Blankenburg, Duchy of Brunswick",     lat: 51.790, lon: 10.955 },
  { id: "mann",        name: "Thomas Mann",             born: 1875, died: 1955, society: "Germany, Switzerland, and the United States", place: "Lübeck, Germany",              lat: 53.866, lon: 10.686, search: "Thomas Mann" },
  { id: "metternich",  name: "Prince Klemens von Metternich", born: 1773, died: 1859, society: "Austrian Empire",                   place: "Koblenz, Electorate of Trier",        lat: 50.356, lon: 7.594, search: "Metternich" },
  { id: "castlereagh", name: "Viscount Castlereagh",    born: 1769, died: 1822, society: "Ireland and Great Britain",               place: "Dublin, Ireland",                     lat: 53.353, lon: -6.264, search: "Castlereagh" },
  { id: "kerouac",     name: "Jack Kerouac",            born: 1922, died: 1969, society: "United States",                           place: "Lowell, Massachusetts",               lat: 42.633, lon: -71.316, search: "Kerouac" },
  { id: "oconnor-flannery", name: "Flannery O’Connor",       born: 1925, died: 1964, society: "United States (Georgia)",                 place: "Savannah, Georgia",                   lat: 32.076, lon: -81.088, search: "Flannery", short: "O’Connor" },
  { id: "hazony",      name: "Yoram Hazony",            born: 1964,             society: "Israel and the United States",            place: "Rehovot, Israel",                     lat: 31.894, lon: 34.811 },
];

// Keep everyone in order of birth (people born the same year keep the order above).
// Anyone whose birth year is not published goes at the end.
window.CONTRIBUTORS.sort(function (a, b) { return (a.born == null ? Infinity : a.born) - (b.born == null ? Infinity : b.born); });

// Every portrait lives at images/painted/<id>.webp. ASSET_VERSION is set by tools/stamp_versions.py
// so browsers fetch new portraits after an update instead of reusing old copies.
window.ASSET_VERSION = "4cd41b85";
window.CONTRIBUTORS.forEach(function (p) { if (!p.image) p.image = "images/painted/" + p.id + ".webp?v=" + window.ASSET_VERSION; });

// Life dates as shown on the site: "1729–1797", "1938–", "106–43 BC", "c. 470–399 BC"
window.lifeSpan = function (p) {
  if (p.born == null) return p.died != null ? "d. " + p.died : "Living";
  var c = p.approx ? "c. " : "";
  if (p.born < 0 && p.died != null && p.died < 0) return c + (-p.born) + "–" + (-p.died) + " BC";
  if (p.born < 0) return c + (-p.born) + " BC–" + (p.died != null ? "AD " + p.died : "");
  return c + p.born + "–" + (p.died != null ? p.died : "");
};

/*
  WHERE THEY WERE ACTIVE
  ----------------------
  The countries (by today's borders, ISO 3166 three-letter codes) to which each thinker's thought is tied: where
  it was formed or done, or where they were notable for it (writing, teaching, lecturing, influence). Not places of
  birth alone, nor a posting or stay that left no mark on the thinking,
  nor short visits or tours. On the Schools page, opening a school tints these countries on the globe,
  within that school's continent (so Tocqueville's American journey, for one, is not listed).
  A country split between continents can be narrowed to one ("TUR@Asia": Anatolia, not Thrace;
  "RUS@Europe": west of the Urals), as the globe splits them. A judgment for each person; correct it here.
*/
window.ACTIVE_IN = {
  "confucius": ["CHN"],
  "mencius": ["CHN"],                     // Zou, Qi, Wei (Liang), Song, Teng
  "socrates": ["GRC"],
  "plato": ["GRC", "ITA"],                 // Athens; three stays at Syracuse, Sicily
  "aristotle": ["GRC"],                    // Athens, Macedonia, Lesbos
  "cato-elder": ["ITA"],
  "cicero": ["ITA", "GRC"],                // Rome; philosophy at Athens and Rhodes
  "cato-younger": ["ITA"],
  "augustine": ["DZA", "TUN", "ITA"],      // Thagaste and Hippo; Carthage; Rome and Milan
  "burke": ["GBR", "IRL"],
  "madison": ["USA"],
  "maistre": ["FRA", "ITA", "CHE", "RUS@Europe"], // Savoy (Chambéry); Turin and Cagliari; Lausanne; St Petersburg
  "hamilton": ["USA"],
  "peel": ["GBR", "IRL"],                  // Chief Secretary for Ireland, 1812–18
  "alaman": ["MEX"],
  "carlyle": ["GBR"],
  "newman": ["GBR", "IRL"],                // the Catholic University in Dublin, 1854–58
  "disraeli": ["GBR"],
  "tocqueville": ["FRA", "USA"],           // Democracy in America
  "cassius-clay": ["USA"],
  "macdonald": ["CAN"],
  "bismarck": ["DEU"],
  "dostoevsky": ["RUS@Europe", "DEU", "CHE"],   // Dresden and Geneva, 1867–71 (The Idiot, Demons)
  "stephen": ["GBR", "IND"],               // legal member of the Viceroy's council, 1869–72
  "roosevelt": ["USA"],
  "santayana": ["USA", "GBR", "ITA"],      // Harvard; England in the First World War; Rome from 1925
  "babbitt": ["USA"],
  "coolidge": ["USA"],
  "liang-qichao": ["CHN", "JPN"],          // exile in Japan, 1898–1912
  "cather": ["USA"],
  "frost": ["USA", "GBR"],                 // England, 1912–15
  "chesterton": ["GBR"],
  "chiang-kai-shek": ["CHN", "TWN"],
  "schmitt": ["DEU"],
  "eliot": ["GBR", "USA"],
  "taft": ["USA"],
  "chen-yinke": ["CHN"],
  "junger": ["DEU", "FRA"],                // both wars in France; Paris, 1941–44
  "lewis": ["GBR"],
  "strauss": ["DEU", "USA"],
  "voegelin": ["AUT", "USA", "DEU"],       // Vienna to 1938; the United States; Munich, 1958–69
  "oakeshott": ["GBR"],
  "burnham": ["USA"],
  "kuehnelt-leddihn": ["AUT", "USA"],      // taught in the United States, 1937–47
  "goldwater": ["USA"],
  "meyer": ["USA"],
  "weaver": ["USA"],
  "reagan": ["USA"],
  "powell": ["GBR"],
  "gomez-davila": ["COL"],
  "nisbet": ["USA"],
  "viereck": ["USA"],
  "kirk": ["USA", "GBR"],                 // St Andrews: The Conservative Mind began as his thesis there
  "kristol": ["USA"],
  "lee-kuan-yew": ["SGP", "MYS"],          // and Malaysia during the merger, 1963–65
  "schlafly": ["USA"],
  "thatcher": ["GBR"],
  "buckley": ["USA"],
  "mishima": ["JPN"],
  "kirkpatrick": ["USA"],
  "moynihan": ["USA"],
  "mcdonald": ["USA"],
  "oconnor": ["USA"],
  "sowell": ["USA"],
  "blainey": ["AUS"],
  "getatchew-haile": ["ETH", "USA"],       // Minnesota after 1975
  "bradford": ["USA"],
  "scalia": ["USA"],
  "buchanan": ["USA"],
  "gottfried": ["USA"],
  "gingrich": ["USA"],
  "scruton": ["GBR"],
  "xiao-gongqin": ["CHN"],
  "francis": ["USA"],
  "clarence-thomas": ["USA"],
  "horn": ["USA"],
  "charlie-kirk": ["USA"],
  "will": ["USA"],
  "sobran": ["USA"],
  "ryn": ["SWE", "USA"],                  // Sweden; Catholic University of America, Washington
  "jacobs": ["USA", "CAN"],               // Greenwich Village, New York, until 1968; Toronto thereafter
  "aquinas": ["ITA", "FRA"],   // Naples, Rome, and Orvieto; the University of Paris
  "leibniz": ["DEU", "FRA"],   // Leipzig, Mainz, Hanover; Paris, 1672–76
  "heidegger": ["DEU"],
  "jung-edgar": ["DEU"],
  "huntington": ["USA"],
  "wilson-james-q": ["USA"],
  "finnis": ["AUS", "GBR", "USA"],   // Adelaide; Oxford, from 1962; Notre Dame, from 1995
  "hamann": ["RUS@Europe", "GBR"],   // Königsberg (now Kaliningrad); London, 1757–58, where his conversion turned his thought
  "herder": ["DEU", "LVA"],   // Riga, 1764–69 (the Fragments, Critical Forests); Bückeburg and Weimar
  "spengler": ["DEU"],
  "mann": ["DEU", "USA"],   // Munich; American exile, 1938–52, lecturing across the country against Hitler
  "metternich": ["AUT"],   // Vienna: foreign minister from 1809, chancellor 1821–48; the Congress of Vienna
  "castlereagh": ["GBR", "IRL", "AUT"],   // Chief Secretary for Ireland and the Act of Union, 1798–1801; Foreign Secretary, 1812–22; the Congress of Vienna
  "kerouac": ["USA"],
  "oconnor-flannery": ["USA"],   // Savannah; Milledgeville (Andalusia), where she wrote nearly all her work
  "hazony": ["ISR", "USA"]                // raised in New Jersey; Jerusalem; the National Conservatism conferences
};
