/*
  Schools of thought, by continent. Shown on the Schools page and on each
  thinker's page.

  To place a thinker in a school, add their id (from contributors.js) to that
  school's "members". A thinker can be in as many schools as fit, on more than
  one continent. The standard: a thinker belongs on every continent where they
  their thought is tied to: where it was formed or done, or where they were
  notable for it (the countries listed for them in ACTIVE_IN, in contributors.js),
  in the school there that fits them best. A posting or stay that left no mark on
  the thinking does not count. A school with no members shows as "None yet"; a continent with
  no schools shows as "No thinkers added yet." Each continent's map is drawn by
  tools/make_continent_maps.py.
*/
window.SCHOOLS = [
  {
    continent: "Europe", map: "images/continents/europe.webp",
    schools: [
      { id: "proto-classical", name: "Proto-Conservative: Greece and Rome",
        about: "Ancient philosophers and statesmen whose ideas of virtue, order, and the mixed constitution later conservatives drew on.",
        members: ["socrates", "plato", "aristotle", "cato-elder", "cicero", "cato-younger"] },
      { id: "burkean-europe", name: "Burkean",
        about: "Reform by continuity: prudence, prescription, and the inherited constitution, after Edmund Burke.",
        members: ["burke", "stephen", "oakeshott", "scruton", "ryn", "kirk"] },
      { id: "liberal-conservative", name: "Liberal Conservative",
        about: "Friends of liberty who held that it survives only with religion, custom, local institutions, and limits on majority rule.",
        members: ["tocqueville", "kuehnelt-leddihn", "oakeshott", "peel"] },
      { id: "counter-enlightenment", name: "Counter-Enlightenment",
        about: "Critics of the Enlightenment's faith in abstract reason, and of the revolution it inspired.",
        members: ["maistre", "dostoevsky", "schmitt", "carlyle", "strauss", "voegelin", "hamann", "herder"] },
      { id: "conservative-revolution", name: "Conservative Revolution",
        about: "German thinkers between the wars who sought a new order beyond both liberalism and the old monarchy.",
        members: ["schmitt", "junger", "jung-edgar", "heidegger", "spengler"] },
      { id: "one-nation", name: "One-Nation Toryism",
        about: "British Toryism of national unity and of the duty the governing owe the governed, named from Disraeli's “two nations” of rich and poor.",
        members: ["disraeli", "powell"] },
      { id: "reactionary-europe", name: "Reactionary",
        about: "Those who seek not only to conserve what remains but to restore an older order that has been lost: a return, rather than a holding action.",
        members: ["maistre", "metternich"] },
      { id: "christian-europe", name: "Christian",
        about: "Thinkers for whom the defense of order rests on Christian faith.",
        members: ["maistre", "newman", "dostoevsky", "chesterton", "eliot", "lewis", "kuehnelt-leddihn", "augustine", "aquinas", "leibniz", "hamann"] },
      { id: "statesmen-europe", name: "Prudent Statesman",
        about: "Statesmen who governed with practical wisdom and restraint.",
        members: ["cato-elder", "cicero", "cato-younger", "peel", "disraeli", "bismarck", "powell", "thatcher", "metternich", "castlereagh"] },
      { id: "literary-europe", name: "Literary",
        about: "Novelists, poets, and essayists who carried the conservative imagination.",
        members: ["carlyle", "dostoevsky", "chesterton", "eliot", "lewis", "junger", "disraeli", "newman", "santayana", "frost", "mann"] },
      { id: "legal-europe", name: "Legal",
        about: "Judges and legal thinkers.",
        members: ["stephen", "schmitt", "cicero", "aquinas", "finnis"] }
    ]
  },
  {
    continent: "North America", map: "images/continents/north-america.webp",
    schools: [
      { id: "burkean-america", name: "Burkean",
        about: "North American heirs of Burke's prudence and respect for inherited institutions.",
        members: ["alaman", "nisbet", "viereck", "kirk", "sowell", "hazony", "jacobs", "huntington"] },
      { id: "liberal-conservative-america", name: "Liberal Conservative",
        about: "Friends of liberty who found in America both its promise and its danger: that equality and majority rule, without religion, mores, and local self-government, lead to a soft despotism.",
        members: ["tocqueville", "kuehnelt-leddihn"] },
      { id: "traditionalist", name: "Traditionalist",
        about: "The post-war revival of tradition, religion, and community, given shape by Russell Kirk's The Conservative Mind (1953).",
        members: ["eliot", "voegelin", "weaver", "nisbet", "viereck", "kirk", "ryn"] },
      { id: "fusionist", name: "Fusionist",
        about: "Frank Meyer's joining of traditional virtue with individual liberty, the creed of National Review's conservatism.",
        members: ["burnham", "goldwater", "meyer", "reagan", "buckley", "will"] },
      { id: "paleoconservative", name: "Paleoconservative",
        about: "Defenders of nation, region, and inherited culture, wary of foreign intervention and critical of neoconservatism.",
        members: ["taft", "mcdonald", "bradford", "buchanan", "gottfried", "francis", "weaver", "sobran", "ryn"] },
      { id: "populist-conservative", name: "Populist Conservative",
        about: "Conservatives who speak for the ordinary citizen, the farmer, the worker, and the small town against concentrated wealth, distant elites, and cosmopolitan fashion.",
        members: ["roosevelt", "cather", "buchanan", "charlie-kirk"] },
      { id: "elite-theory-america", name: "Elite Theory Right",
        about: "Students of Mosca, Pareto, and Michels, who hold that every society is ruled by an organized minority, and that politics is a contest between elites, not between the people and their rulers.",
        members: ["burnham", "francis"] },
      { id: "neoconservative", name: "Neoconservative",
        about: "Former liberals and leftists who turned to conservatism from the 1960s on.",
        members: ["kristol", "kirkpatrick", "moynihan", "wilson-james-q"] },
      { id: "straussian", name: "Straussian",
        about: "Leo Strauss, his students, and those he shaped: a return to the classical political philosophers against modern relativism and historicism.",
        members: ["strauss", "kristol"] },
      { id: "new-humanism", name: "New Humanism",
        about: "Irving Babbitt's call for inner restraint and a humane standard against romanticism and naturalism.",
        members: ["babbitt", "eliot", "ryn"] },
      { id: "christian-america", name: "Christian",
        about: "Thinkers for whom the defense of order rests on Christian faith.",
        members: ["alaman", "kirk", "schlafly", "cassius-clay", "buckley", "charlie-kirk", "horn", "getatchew-haile", "finnis", "oconnor-flannery"] },
      { id: "statesmen-america", name: "Prudent Statesman",
        about: "Statesmen who governed with practical wisdom and restraint.",
        members: ["madison", "hamilton", "alaman", "roosevelt", "taft", "cassius-clay", "macdonald", "coolidge", "goldwater", "reagan", "gingrich", "kirkpatrick", "moynihan"] },
      { id: "literary-america", name: "Literary",
        about: "Poets, novelists, and essayists who carried the conservative imagination.",
        members: ["santayana", "cather", "frost", "viereck", "kirk", "kerouac", "oconnor-flannery"] },
      { id: "legal-america", name: "Legal",
        about: "Framers, judges, and legal thinkers.",
        members: ["madison", "hamilton", "oconnor", "scalia", "clarence-thomas", "finnis"] }
    ]
  },
  {
    continent: "South America", map: "images/continents/south-central-america.webp",
    schools: [
      { id: "counter-enlightenment-latin-america", name: "Counter-Enlightenment",
        about: "Critics of the Enlightenment's faith in abstract reason, and of the revolution it inspired.",
        members: ["gomez-davila"] },
      { id: "reactionary-latin-america", name: "Reactionary",
        about: "Those who seek not only to conserve what remains but to restore an older order that has been lost: a return, rather than a holding action.",
        members: ["gomez-davila"] },
      { id: "christian-latin-america", name: "Christian",
        about: "Thinkers for whom the defense of order rests on Christian faith.",
        members: ["gomez-davila"] },
      { id: "literary-latin-america", name: "Literary",
        about: "Writers who carried the conservative imagination.",
        members: ["gomez-davila"] }
    ]
  },
  {
    continent: "Africa", map: "images/continents/africa.webp",
    schools: [
      { id: "proto-church-fathers", name: "Proto-Conservative: Church Fathers",
        about: "The early Christian writers of the Roman world, whose account of fallen human nature and of the limits of the earthly city set Western politics against the hope of perfecting man.",
        members: ["augustine"] },
      { id: "christian-africa", name: "Christian",
        about: "Thinkers for whom the defense of order rests on Christian faith.",
        members: ["augustine"] },
      { id: "ethiopian-constitutional-monarchist", name: "Ethiopian Constitutional Monarchist",
        about: "Defenders of the constitutional order of the Solomonic monarchy and the Ethiopian Orthodox Church, under the constitutions of 1931 and 1955, against the Marxist revolution of 1974.",
        members: ["getatchew-haile"] }
    ]
  },
  {
    continent: "Asia", map: "images/continents/asia.webp",
    schools: [
      { id: "confucian", name: "Proto-Conservative: Confucian",
        about: "The teaching of ritual, filial piety, and government by virtue, the root of the Chinese conservative tradition.",
        members: ["confucius", "mencius"] },
      { id: "late-qing-reform", name: "Late-Qing Reform",
        about: "Reformers who sought constitutional government for China while keeping its cultural inheritance.",
        members: ["liang-qichao"] },
      { id: "xueheng", name: "Xueheng School",
        about: "The Critical Review circle of the 1920s and 1930s, which defended Chinese tradition against the New Culture Movement, drawing on Babbitt's New Humanism.",
        members: ["chen-yinke"] },
      { id: "tridemism", name: "Tridemism",
        about: "The conservative reading of Sun Yat-sen's Three Principles of the People, by Dai Jitao and Chiang Kai-shek.",
        members: ["chiang-kai-shek"] },
      { id: "new-confucianism", name: "New Confucianism",
        about: "Twentieth-century philosophers who renewed Confucian thought in dialogue with the West.",
        members: [] },
      { id: "neo-authoritarianism", name: "Neo-authoritarianism",
        about: "China's “new conservatism” after 1989: gradual, state-led reform against radicalism.",
        members: ["xiao-gongqin"] },
      { id: "shared-values", name: "Shared Values",
        about: "Singapore's communitarian creed, adopted by Parliament in 1991: nation before community and society above self, the family as the basic unit of society, consensus over conflict.",
        members: ["lee-kuan-yew"] },
      { id: "kokutai", name: "Japanese Kokutai",
        about: "Defenders of the kokutai, Japan's “national essence”: the unbroken imperial line and the bond of emperor, people, and tradition, held above the borrowed forms of Western modernity.",
        members: ["mishima"] },
      { id: "reactionary-asia", name: "Reactionary",
        about: "Those who seek not only to conserve what remains but to restore an older order that has been lost: a return, rather than a holding action.",
        members: ["mishima"] },
      { id: "literary-asia", name: "Literary",
        about: "Writers who carried the conservative imagination.",
        members: ["mishima"] },
      { id: "national-conservative-israel", name: "National Conservative",
        about: "Yoram Hazony's case, from Jerusalem, for the independent nation-state, scripture, and inherited tradition against liberal universalism and empire.",
        members: ["hazony"] },
      { id: "statesmen-asia", name: "Prudent Statesman",
        about: "Statesmen who governed with practical wisdom and restraint.",
        members: ["lee-kuan-yew", "chiang-kai-shek"] }
    ]
  },
  {
    continent: "Oceania", map: "images/continents/oceania.webp",
    schools: [
      { id: "burkean-oceania", name: "Burkean",
        about: "Defenders of inherited institutions and of a confident national history against radical revision.",
        members: ["blainey"] }
    ]
  }
];

// Every school a thinker belongs to: [{continent, school}]
window.schoolsOf = function (id) {
  var out = [];
  (window.SCHOOLS || []).forEach(function (c) {
    c.schools.forEach(function (s) { if (s.members.indexOf(id) >= 0) out.push({ continent: c.continent, school: s }); });
  });
  return out;
};
