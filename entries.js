/*
  THE READING LIST
  ----------------
  Every entry on the site comes from this file. To add one, copy an entry,
  paste it where it belongs in time, and change the details.

  Fields:
    title    the title of the work
    book     true if the title should be italic (books and long works)
    author   who wrote, said, or recorded it
    date     the date as it should be shown on the site
    year     the year used to place it on the timeline
    kind     Book, Essay, Speech, Document, Story, or Video
    note     optional subtitle or short description
    source   the name of the site the link goes to
    url      the link
    onsite   optional: the id of a full text in texts/ (e.g. "analects"); the
             entry then opens on this site instead of an outside link
    watch    optional: true when that page also has a video of the work; the
             entry's tag then reads "Read and watch here"
    watchUrl optional: a link to a recording kept elsewhere (watchSource names
             the site); the entry then shows a second tag, "Watch offsite"
*/

window.SECTIONS = [
  { id: "realizing", name: "Realizing Conservatism" }
];

window.ENTRIES = [
  {
    section: "realizing",
    title: "The Analects",
    book: true,
    author: "Confucius",
    date: "c. 5th century BC (translated by James Legge, 1861)",
    year: -479,
    kind: "Book",
    note: "The sayings of Confucius as gathered by his disciples, in twenty books. Full text on this site.",
    onsite: "analects"
  },
  {
    section: "realizing",
    title: "Mencius",
    book: true,
    author: "Mencius",
    date: "compiled about 300 BC (translated by Robert Eno, 2016)",
    year: -300,
    kind: "Book",
    note: "Mencius's conversations with the kings of the Warring States and with his disciples: government by humanity and right, the people as the root of the state, and human nature as good. Full text of Robert Eno's teaching translation on this site, by his terms for not-for-profit educational use.",
    onsite: "mencius"
  },
  {
    section: "realizing",
    title: "Gorgias",
    book: true,
    author: "Plato",
    date: "c. 380 BC (translated by Benjamin Jowett, 1871)",
    year: -380,
    kind: "Book",
    note: "Socrates questions the orator Gorgias, his pupil Polus, and the politician Callicles on rhetoric, power, and whether it is better to suffer wrong than to do it. Full text of Jowett's translation on this site.",
    onsite: "gorgias"
  },
  {
    section: "realizing",
    title: "Symposium",
    book: true,
    author: "Plato",
    date: "c. 385–370 BC (translated by Benjamin Jowett, 1871)",
    year: -378,
    kind: "Book",
    note: "Speeches in praise of Love at the poet Agathon's banquet, up to Socrates' account of Diotima's teaching and the drunken Alcibiades' praise of Socrates. Full text of Jowett's translation on this site.",
    onsite: "symposium"
  },
  {
    section: "realizing",
    title: "Phaedo",
    book: true,
    author: "Plato",
    date: "c. 380–360 BC (translated by Benjamin Jowett, 1871)",
    year: -377,
    kind: "Book",
    note: "Phaedo tells how Socrates spent his last day in prison arguing for the immortality of the soul, and how he died. Full text of Jowett's translation on this site.",
    onsite: "phaedo"
  },
  {
    section: "realizing",
    title: "The Republic",
    book: true,
    author: "Plato",
    date: "c. 375 BC (translated by Benjamin Jowett, 1871)",
    year: -375,
    kind: "Book",
    note: "Socrates' dialogue on justice: what it is in a city and in a soul, the education of guardians, the philosopher-ruler, and the decline of regimes. Full text of Jowett's translation on this site.",
    onsite: "republic"
  },
  {
    section: "realizing",
    title: "Laws",
    book: true,
    author: "Plato",
    date: "c. 348 BC (translated by Benjamin Jowett, 1871)",
    year: -348,
    kind: "Book",
    note: "Plato's last and longest dialogue: an Athenian, a Cretan, and a Spartan frame the laws of a new city, from its founding and education to its religion and its guardians. Full text of Jowett's translation on this site.",
    onsite: "laws"
  },
  {
    section: "realizing",
    title: "The Nicomachean Ethics",
    book: true,
    author: "Aristotle",
    date: "c. 340–330 BC (translated by D. P. Chase, 1847)",
    year: -335,
    kind: "Book",
    note: "Aristotle's account of the good life: happiness as activity in accordance with virtue, the virtues as means between extremes, practical wisdom, friendship, and contemplation. Full text of Chase's translation on this site.",
    onsite: "ethics"
  },
  {
    section: "realizing",
    title: "Politics",
    book: true,
    author: "Aristotle",
    date: "c. 335–322 BC (translated by William Ellis, 1776)",
    year: -330,
    kind: "Book",
    note: "The household and the city, the kinds of constitution and how each is preserved or overthrown, and the best state and the education of its citizens. Full text of Ellis's translation on this site.",
    onsite: "politics"
  },
  {
    section: "realizing",
    title: "The Athenian Constitution",
    book: true,
    author: "Aristotle",
    date: "c. 330–322 BC (translated by Frederic G. Kenyon, 1891)",
    year: -326,
    kind: "Book",
    note: "The history of Athens' constitution from the earliest times to the restored democracy, and an account of how its offices and courts worked in Aristotle's day. Full text of Kenyon's translation on this site.",
    onsite: "athenian-constitution"
  },
  {
    section: "realizing",
    title: "The Confessions",
    book: true,
    author: "Saint Augustine of Hippo",
    date: "c. 397–400 (translated by Edward Bouverie Pusey, 1838)",
    year: 397,
    kind: "Book",
    note: "Augustine's account, addressed to God, of his restless youth, his years among the Manichees and the rhetoricians, his conversion in a garden at Milan, and the death of his mother Monica; then memory, time, and creation. Full text of Pusey's translation on this site.",
    onsite: "confessions"
  },
  {
    section: "realizing",
    title: "On the Republic",
    book: true,
    author: "Cicero",
    date: "54–51 BC (translated by Clinton Walker Keyes, 1928)",
    year: -54,
    kind: "Book",
    note: "Scipio Aemilianus and his friends ask what a commonwealth is, and answer: the property of a people, joined by agreement about justice. They judge the best constitution to be a balance of kingship, aristocracy, and democracy, as Rome's grew to be, and end with Scipio's Dream. Much of the work survives only in a palimpsest found in 1819. Full text of Keyes's translation on this site.",
    onsite: "republic-cicero"
  },
  {
    section: "realizing",
    title: "Treatise on the Laws",
    book: true,
    author: "Cicero",
    date: "c. 52 BC (translated by Francis Barham, 1842)",
    year: -52,
    kind: "Book",
    note: "A dialogue at Cicero's villa at Arpinum with his brother Quintus and Atticus: law as right reason in agreement with nature, then the laws of religion and of the magistrates for the best commonwealth. Full text of Barham's translation on this site.",
    onsite: "laws-cicero"
  },
  {
    section: "realizing",
    title: "On Duties",
    book: true,
    author: "Cicero",
    date: "44 BC (translated by Walter Miller, 1913)",
    year: -44,
    kind: "Book",
    note: "Cicero's last philosophical work, written to his son: what is morally right, what is expedient, and why the two never truly conflict. Full text of Miller's translation on this site.",
    onsite: "on-duties"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 1: General Introduction",
    author: "Alexander Hamilton",
    date: "October 27, 1787",
    year: 1787,
    kind: "Essay",
    note: "The opening paper: Hamilton sets out the plan of the series and asks whether societies can establish good government “from reflection and choice,” or must depend on “accident and force.” Full text on this site.",
    onsite: "federalist-01"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 9: The Union as a Safeguard Against Domestic Faction and Insurrection",
    author: "Alexander Hamilton",
    date: "November 21, 1787",
    year: 1787,
    kind: "Essay",
    note: "Hamilton on how a large, firm Union guards against the faction and upheaval that wrecked the small republics of Greece and Italy, answering Montesquieu with Montesquieu. Full text on this site.",
    onsite: "federalist-09"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 10: The Union as a Safeguard Against Domestic Faction and Insurrection (continued)",
    author: "James Madison",
    date: "November 22, 1787",
    year: 1787,
    kind: "Essay",
    note: "Madison's most famous paper: faction is sown in the nature of man, so its causes cannot be removed, only its effects controlled, and a large republic controls them best. Full text on this site.",
    onsite: "federalist-10"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 14: Objections to the Proposed Constitution From Extent of Territory Answered",
    author: "James Madison",
    date: "November 30, 1787",
    year: 1787,
    kind: "Essay",
    note: "Madison answers the claim that a republic cannot govern so wide a country, distinguishing a republic from a democracy and urging Americans not to shrink from novelty. Full text on this site.",
    onsite: "federalist-14"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 15: The Insufficiency of the Present Confederation to Preserve the Union",
    author: "Alexander Hamilton",
    date: "December 1, 1787",
    year: 1787,
    kind: "Essay",
    note: "Hamilton on the failures of the Articles of Confederation, and why a government must reach individuals rather than legislate for states in their collective capacity. Full text on this site.",
    onsite: "federalist-15"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 37: Concerning the Difficulties of the Convention in Devising a Proper Form of Government",
    author: "James Madison",
    date: "January 11, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison on why the Convention's task was so hard, and why no plan of government could be faultless. Full text on this site.",
    onsite: "federalist-37"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 39: The Conformity of the Plan to Republican Principles",
    author: "James Madison",
    date: "January 16, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison defines a republic and argues that the proposed Constitution is “neither a national nor a federal” one, but a composition of both. Full text on this site.",
    onsite: "federalist-39"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 47: The Particular Structure of the New Government and the Distribution of Power Among Its Different Parts",
    author: "James Madison",
    date: "January 30, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison on the separation of powers: what Montesquieu meant by the maxim, how far the state constitutions keep it, and why the Constitution does not violate it. Full text on this site.",
    onsite: "federalist-47"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 48: These Departments Should Not Be So Far Separated as to Have No Constitutional Control Over Each Other",
    author: "James Madison",
    date: "February 1, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison on why “parchment barriers” cannot keep the branches apart, and why in a republic it is the legislature’s ambition the people must guard against most. Full text on this site.",
    onsite: "federalist-48"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 49: Method of Guarding Against the Encroachments of Any One Department of Government by Appealing to the People Through a Convention",
    author: "James Madison",
    date: "February 2, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison answers Jefferson’s proposal to settle disputes between the branches by calling conventions of the people, warning that frequent appeals would unsettle the veneration a government needs. Full text on this site.",
    onsite: "federalist-49"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 51: The Structure of the Government Must Furnish the Proper Checks and Balances Between the Different Departments",
    author: "James Madison",
    date: "February 6, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison on checks and balances: \u201cAmbition must be made to counteract ambition.\u201d Full text on this site.",
    onsite: "federalist-51"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 62: The Senate",
    author: "James Madison",
    date: "February 27, 1788",
    year: 1788,
    kind: "Essay",
    note: "Madison on the Senate's qualifications, appointment, and equal representation of the states, and on the evils of mutable legislation. Full text on this site.",
    onsite: "federalist-62"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 78: The Judiciary Department",
    author: "Alexander Hamilton",
    date: "May 28, 1788",
    year: 1788,
    kind: "Essay",
    note: "Hamilton on the courts as \u201cthe least dangerous\u201d branch, judicial review, and judges holding office during good behavior. Full text on this site.",
    onsite: "federalist-78"
  },
  {
    section: "realizing",
    title: "The Federalist Papers No. 84: Certain General and Miscellaneous Objections to the Constitution Considered and Answered",
    author: "Alexander Hamilton",
    date: "May 28, 1788",
    year: 1788,
    kind: "Essay",
    note: "Hamilton's case against adding a bill of rights: the Constitution “is itself, in every rational sense, and to every useful purpose, a bill of rights.” Full text on this site.",
    onsite: "federalist-84"
  },
  {
    section: "realizing",
    title: "Reflections on the Revolution in France",
    book: true,
    author: "Edmund Burke",
    date: "November 1, 1790",
    year: 1790,
    kind: "Book",
    note: "Burke's long letter to a young gentleman in Paris on the Revolution in France and its admirers in England. Full text on this site.",
    onsite: "reflections"
  },
  {
    section: "realizing",
    title: "Report on the Subject of Manufactures",
    author: "Alexander Hamilton",
    date: "December 5, 1791",
    year: 1791,
    kind: "Document",
    note: "Hamilton's report to the House of Representatives as Secretary of the Treasury, making the case for encouraging American manufacturing with duties, bounties, and public works. Full text on this site.",
    onsite: "report-on-manufactures"
  },
  {
    section: "realizing",
    title: "Essay on the Generative Principle of Political Constitutions",
    book: true,
    author: "Joseph de Maistre",
    date: "1814 (English translation, Boston, 1847)",
    year: 1814,
    kind: "Book",
    note: "Maistre's argument that no constitution is made by deliberation or written down at a stroke: what is fundamental grows unwritten, under Providence, and paper charters only declare it. Full text of the 1847 translation on this site.",
    onsite: "generative-principle"
  },
  {
    section: "realizing",
    title: "Letters on the Spanish Inquisition",
    book: true,
    author: "Joseph de Maistre",
    date: "1815 (English version, London, 1838)",
    year: 1815,
    kind: "Book",
    note: "Letters written at Moscow to a Russian nobleman, arguing that the Inquisition was a royal court, not a priestly one, and that it spared Spain the religious wars of its neighbours. Full text of John Fletcher's 1838 English version, with his notes, on this site.",
    onsite: "letters-on-the-inquisition"
  },
  {
    section: "realizing",
    title: "Democracy in America, Volume I",
    book: true,
    author: "Alexis de Tocqueville",
    date: "1835",
    year: 1835,
    kind: "Book",
    note: "The American township, the Constitution, parties, the press, associations, and the tyranny of the majority, from Tocqueville's journey of 1831–32. Henry Reeve's translation, full text on this site.",
    onsite: "democracy-in-america-1"
  },
  {
    section: "realizing",
    title: "Democracy in America, Volume II",
    book: true,
    author: "Alexis de Tocqueville",
    date: "1840",
    year: 1840,
    kind: "Book",
    note: "How equality shapes American thought, feeling, and manners: individualism, associations, religion, and the mild despotism democratic nations have to fear. Henry Reeve's translation, full text on this site.",
    onsite: "democracy-in-america-2"
  },
  {
    section: "realizing",
    title: "Liberty, Equality, Fraternity",
    book: true,
    author: "James Fitzjames Stephen",
    date: "1873",
    year: 1873,
    kind: "Book",
    note: "Stephen's reply to Mill's On Liberty, Utilitarianism, and The Subjection of Women: liberty, equality, and fraternity are not ends in themselves, and coercion, by law and by opinion, is a permanent part of social life. Text of the second edition (1874), full text on this site.",
    onsite: "liberty-equality-fraternity"
  },
  {
    section: "realizing",
    title: "Sartor Resartus",
    book: true,
    author: "Thomas Carlyle",
    date: "1833–34 (in Fraser's Magazine; as a book, 1836)",
    year: 1833,
    kind: "Book",
    note: "The life and \u201cPhilosophy of Clothes\u201d of an imaginary German professor, Diogenes Teufelsdröckh: a satire that becomes Carlyle's own passage from the Everlasting No to the Everlasting Yea. Full text on this site.",
    onsite: "sartor-resartus"
  },
  {
    section: "realizing",
    title: "The French Revolution: A History",
    book: true,
    author: "Thomas Carlyle",
    date: "1837",
    year: 1837,
    kind: "Book",
    note: "Carlyle's history of the Revolution in three volumes, The Bastille, The Constitution, and The Guillotine, from the death of Louis XV to the whiff of grapeshot in 1795. Full text on this site.",
    onsite: "french-revolution"
  },
  {
    section: "realizing",
    title: "On Heroes, Hero-Worship, and the Heroic in History",
    book: true,
    author: "Thomas Carlyle",
    date: "1841 (lectures given in May 1840)",
    year: 1841,
    kind: "Book",
    note: "Six lectures on the great man as divinity, prophet, poet, priest, man of letters, and king, from Odin and Mahomet to Cromwell and Napoleon. Full text on this site.",
    onsite: "heroes"
  },
  {
    section: "realizing",
    title: "Past and Present",
    book: true,
    author: "Thomas Carlyle",
    date: "1843",
    year: 1843,
    kind: "Book",
    note: "The \u201ccondition of England\u201d in the distress of the early 1840s, set beside the twelfth-century abbey of Bury St Edmunds under Abbot Samson: work, aristocracy, and the cash nexus. Full text on this site.",
    onsite: "past-and-present"
  },
  {
    section: "realizing",
    title: "Latter-Day Pamphlets",
    book: true,
    author: "Thomas Carlyle",
    date: "1850",
    year: 1850,
    kind: "Book",
    note: "Carlyle's pamphlets of 1850 on the state of England: democracy, model prisons, Downing Street, the stump-orator, Parliament, Hudson's statue, and Jesuitism. All eight are on this site.",
    onsite: "latter-day-pamphlets"
  },
  {
    section: "realizing",
    title: "Loss and Gain: The Story of a Convert",
    book: true,
    author: "John Henry Newman",
    date: "1848",
    year: 1848,
    kind: "Book",
    note: "Newman's novel of Oxford in the 1840s: Charles Reding, an undergraduate, argues and reads his way from the Church of England to Rome. Full text on this site.",
    onsite: "loss-and-gain"
  },
  {
    section: "realizing",
    title: "Apologia pro Vita Sua",
    book: true,
    author: "John Henry Newman",
    date: "1864",
    year: 1864,
    kind: "Book",
    note: "Newman's answer to Charles Kingsley's charge of dishonesty: the history of his religious opinions from childhood to his reception into the Catholic Church in 1845. The first edition's text, with the replies to Kingsley. Full text on this site.",
    onsite: "apologia"
  },
  {
    section: "realizing",
    title: "An Essay in Aid of a Grammar of Assent",
    book: true,
    author: "John Henry Newman",
    date: "1870",
    year: 1870,
    kind: "Book",
    note: "How we come to be certain of things we cannot strictly prove: notional and real assent, inference, certitude, and the \u201cillative sense,\u201d applied at last to belief in God and in Christianity. Full text on this site.",
    onsite: "grammar-of-assent"
  },
  {
    section: "realizing",
    title: "O Pioneers!",
    book: true,
    author: "Willa Cather",
    date: "1913",
    year: 1913,
    kind: "Book",
    note: "Alexandra Bergson holds her family's land on the Nebraska Divide and makes it flourish, while love and violence run through the next generation. Full text on this site.",
    onsite: "o-pioneers"
  },
  {
    section: "realizing",
    title: "The Song of the Lark",
    book: true,
    author: "Willa Cather",
    date: "1915",
    year: 1915,
    kind: "Book",
    note: "Thea Kronborg, a minister's daughter from a Colorado railroad town, finds her vocation as a singer: Cather's novel of an artist's growing up. Full text on this site.",
    onsite: "song-of-the-lark"
  },
  {
    section: "realizing",
    title: "My Ántonia",
    book: true,
    author: "Willa Cather",
    date: "1918",
    year: 1918,
    kind: "Book",
    note: "Jim Burden remembers Ántonia Shimerda, a Bohemian immigrant girl, and their childhood on the Nebraska prairie. Full text on this site.",
    onsite: "my-antonia"
  },
  {
    section: "realizing",
    title: "Death Comes for the Archbishop",
    book: true,
    author: "Willa Cather",
    date: "1927",
    year: 1927,
    kind: "Book",
    note: "Bishop Jean Marie Latour and his vicar Joseph Vaillant build the Church in New Mexico after 1851, across forty years. Full text on this site.",
    onsite: "death-comes-for-the-archbishop"
  },
  {
    section: "realizing",
    title: "Citizenship in a Republic (The Man in the Arena)",
    author: "Theodore Roosevelt",
    date: "April 23, 1910",
    year: 1910,
    kind: "Speech",
    note: "Roosevelt's address at the Sorbonne, Paris, on the duties of the citizen in a republic; it holds the passage on “the man who is actually in the arena.” Full text on this site.",
    onsite: "citizenship-in-a-republic"
  },
  {
    section: "realizing",
    title: "The Yellow Bird",
    author: "G. K. Chesterton",
    date: "1921",
    year: 1921,
    kind: "Story",
    note: "A Gabriel Gale story: a Russian professor who preaches liberty frees a canary from its cage, a goldfish from its bowl, and at last himself from everything, and so destroys himself. Full text on this site.",
    onsite: "the-yellow-bird"
  },
  {
    section: "realizing",
    title: "But—I'm a Conservative!",
    author: "Peter Viereck",
    date: "April 1940",
    year: 1940,
    kind: "Essay",
    note: "Viereck's manifesto at twenty-three, written after the Hitler-Stalin pact: a conservatism of Law, absolute standards, and civil liberties, set against both the fellow travelers and the Liberty Leaguers, and open to economic reform. Full text on this site.",
    onsite: "but-im-a-conservative"
  },
  {
    section: "realizing",
    title: "The Conservative Mind",
    book: true,
    author: "Russell Kirk",
    date: "May 1953",
    year: 1953,
    kind: "Book",
    source: "Internet Archive",
    url: "https://archive.org/details/conservativemind00kirk_0"
  },
  {
    section: "realizing",
    title: "On Being Conservative",
    author: "Michael Oakeshott",
    date: "1956",
    year: 1956,
    kind: "Essay",
    source: "Aleteia",
    url: "https://wp.aleteia.org/wp-content/uploads/sites/2/2014/02/on_being_conservative.pdf"
  },
  {
    section: "realizing",
    title: "On Debate and Existence",
    book: true,
    author: "Eric Voegelin",
    date: "Spring 1959 (republished September 21, 2026)",
    year: 1959,
    kind: "Essay",
    source: "Modern Age",
    url: "https://modernagejournal.com/on-debate-and-existence/246195/"
  },
  {
    section: "realizing",
    title: "The Conscience of a Conservative",
    book: true,
    author: "Barry Goldwater",
    date: "1960",
    year: 1960,
    kind: "Book",
    note: "The senator's short case for limited government, states' rights, free labor and markets, and victory over Communism, which made him the conservative movement's standard-bearer. Full text on this site.",
    onsite: "conscience-of-a-conservative"
  },
  {
    section: "realizing",
    title: "A Normal Country in a Normal Time",
    author: "Jeane Kirkpatrick",
    date: "Fall 1990",
    year: 1990,
    kind: "Essay",
    note: "Her case, as the Cold War ended, for an America that puts its own people first, keeps foreign policy under democratic control, and gives up the burdens of a superpower. Full text on this site.",
    onsite: "normal-country"
  },
  {
    section: "realizing",
    title: "Peter Viereck lecturing at UCLA on Liberalism vs Conservatism",
    author: "Peter Viereck",
    date: "March 15, 1964",
    year: 1964,
    kind: "Video",
    source: "Irv and Xiaoyan Drasnin Communication Archive (YouTube)",
    url: "https://www.youtube.com/watch?v=FuAyybx1jYg"
  },
  {
    section: "realizing",
    title: "A Time for Choosing",
    author: "Ronald Reagan",
    date: "October 27, 1964",
    year: 1964,
    kind: "Speech",
    note: "\u201cThe Speech\u201d: Reagan's televised address for Barry Goldwater a week before the 1964 election, which made him a national political figure. Full text on this site, with the Reagan Library's recording.",
    onsite: "time-for-choosing",
    watch: true
  },
  {
    section: "realizing",
    title: "\u201cRivers of Blood\u201d speech",
    author: "Enoch Powell",
    date: "April 20, 1968",
    year: 1968,
    kind: "Speech",
    note: "Delivered to a Conservative meeting in Birmingham, on Commonwealth immigration and the Race Relations Bill then before Parliament. Full text on this site.",
    onsite: "rivers-of-blood"
  },
  {
    section: "realizing",
    title: "Richard M. Weaver: An Appreciation",
    author: "Frank S. Meyer",
    date: "Summer–Fall 1970 (republished September 18, 2026)",
    year: 1970,
    kind: "Essay",
    note: "From 1970: He proved that conservatism is authentically American.",
    source: "Modern Age",
    url: "https://modernagejournal.com/richard-m-weaver/227985/"
  },
  {
    section: "realizing",
    title: "Conservatives and Libertarians: Uneasy Cousins",
    author: "Robert Nisbet",
    date: "Winter 1980 (republished September 30, 2026)",
    year: 1980,
    kind: "Essay",
    note: "Their family resemblance can be traced to their love of freedom.",
    source: "Modern Age",
    url: "https://modernagejournal.com/conservatives-and-libertarians/228753/"
  },
  {
    section: "realizing",
    title: "Libertarians: The Chirping Sectaries",
    author: "Russell Kirk",
    date: "Fall 1981",
    year: 1981,
    kind: "Essay",
    note: "Kirk's case in Modern Age against any alliance of conservatives and libertarians, from Mill's On Liberty and Stephen's reply to Chesterton's \u201cyellow bird.\u201d Full text on this site.",
    onsite: "chirping-sectaries"
  },
  {
    section: "realizing",
    title: "The Neoconservatives: An Endangered Species",
    author: "Russell Kirk",
    date: "December 15, 1988",
    year: 1988,
    kind: "Speech",
    note: "Kirk's Heritage Lecture of October 6, 1988, the last of his four that year on \u201cVarieties of the Conservative Impulse\u201d: a reckoning with the Neoconservatives, their achievements, and their infatuation with ideology. Full text on this site.",
    onsite: "neoconservatives-endangered-species"
  },
  {
    section: "realizing",
    title: "Beautiful Losers: Essays on the Failure of American Conservatism",
    book: true,
    author: "Samuel T. Francis",
    date: "1993 (paperback August 1994)",
    year: 1993,
    kind: "Book",
    source: "Internet Archive",
    url: "https://archive.org/details/beautifullosers00samu"
  },
  {
    section: "realizing",
    title: "Leviathan and Its Enemies: Mass Organization and Managerial Power in Twentieth-Century America",
    book: true,
    author: "Samuel T. Francis",
    date: "completed 1995 (published 2016)",
    year: 1995,
    kind: "Book",
    note: "His reworking of James Burnham's managerial revolution: how a new elite of managers in state, economy, and culture displaced the old bourgeois order, and the Middle American resistance it provoked. Found among his papers after his death. Full text on this site.",
    onsite: "leviathan-and-its-enemies"
  },
  {
    section: "realizing",
    title: "“The Speech”: Maintaining Sanity in an Insane World",
    author: "Forrest McDonald",
    date: "2002",
    year: 2002,
    kind: "Speech",
    note: "McDonald’s farewell to his last class at the University of Alabama: four suggestions for staying sane in an insane world, from keeping an open mind and guarding the language to learning to see through the eyes of others and rejoicing in the miracle of existence. Full text on this site.",
    onsite: "mcdonald-the-speech"
  },
  {
    section: "realizing",
    title: "In Depth with Forrest McDonald",
    author: "C-SPAN",
    date: "July 4, 2004",
    year: 2004,
    kind: "Video",
    note: "Forrest McDonald, Distinguished University Research Professor emeritus at the University of Alabama, spoke about his career and his writings.",
    source: "C-SPAN",
    url: "https://www.c-span.org/program/in-depth/forrest-mcdonald/171765"
  },
  {
    section: "realizing",
    title: "Remembering Alexis de Tocqueville",
    author: "Patrick J. Deneen",
    date: "March 2011 (republished March 15, 2025)",
    year: 2011,
    kind: "Essay",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2015/03/alexis-de-tocqueville-equality-tyranny-despotism-democracy-patrick-deneen.html"
  },
  {
    section: "realizing",
    title: "The Menace of the Herd, or Procrustes at Large",
    book: true,
    author: "Erik von Kuehnelt-Leddihn",
    date: "1943",
    year: 1943,
    kind: "Book",
    note: "His first book in America, against mass democracy and its drift toward the total state, published under the pen name F. S. Campbell. Full text on this site.",
    onsite: "menace-of-the-herd"
  },
  {
    section: "realizing",
    title: "Leftism Revisited: From de Sade and Marx to Hitler and Pol Pot",
    book: true,
    author: "Erik von Kuehnelt-Leddihn",
    date: "1990",
    year: 1990,
    kind: "Book",
    note: "The enlarged and revised version of his Leftism (1974): a history of the Left from the French Revolution on, by a self-described liberal of the extreme right. At the Internet Archive.",
    source: "Internet Archive",
    url: "https://archive.org/details/leftismrevisited00kueh"
  },
  {
    section: "realizing",
    title: "Liberty or Equality: The Challenge of Our Time",
    book: true,
    author: "Erik von Kuehnelt-Leddihn",
    date: "1952",
    year: 1952,
    kind: "Book",
    note: "His argument that democratic equality, not liberty, leads to the total state, and that the old liberal tradition is on the side of liberty against equality. Full text on this site.",
    onsite: "liberty-or-equality"
  },
  {
    section: "realizing",
    title: "The Timeless Christian",
    book: true,
    author: "Erik von Kuehnelt-Leddihn",
    date: "1969",
    year: 1969,
    kind: "Book",
    note: "Published by the Franciscan Herald Press, Chicago. To borrow at the Internet Archive.",
    source: "Internet Archive",
    url: "https://archive.org/details/timelesschristia0000unse"
  },
  {
    section: "realizing",
    title: "Remembering Erik von Kuehnelt-Leddihn",
    author: "F. Cooper Adamo",
    date: "undated (after 2020)",
    year: 2021,
    kind: "Essay",
    note: "A remembrance of Erik von Kuehnelt-Leddihn, his books, and his circle, in the magazine's Remembering the Right series.",
    source: "Chronicles",
    url: "https://chroniclesmagazine.org/remembering-the-right/remembering-erik-von-kuehnelt-leddihn/"
  },
  {
    section: "realizing",
    title: "In Defense of Elitism",
    author: "Sir Roger Scruton",
    date: "September 2014",
    year: 2014,
    kind: "Speech",
    note: "Do you want to live in a world where everyone gets an “A”? His address at the University of Baltimore on envy, orthodoxy, and scapegoating, and the case for standards and inherited culture against the tyranny of the majority. Full text on this site, with the recording.",
    onsite: "in-defense-of-elitism",
    watch: true
  },
  {
    section: "realizing",
    title: "A Thing Called Civilization",
    author: "Sir Roger Scruton",
    date: "September 19, 2019",
    year: 2019,
    kind: "Speech",
    note: "His last speech, accepting the Intercollegiate Studies Institute's Defender of Western Civilization award, months before his death.",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2026/02/thing-called-civilization-roger-scruton-timeless.html",
    watchUrl: "https://youtu.be/IDIeSbxK24g",
    watchSource: "YouTube"
  },
  {
    section: "realizing",
    title: "Russell Kirk the Conservative, Russell Kirk the Man",
    author: "Glenn Moots",
    date: "April 28, 2017",
    year: 2017,
    kind: "Essay",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2017/04/kirk-conservative-kirk-man-glenn-moots.html"
  },
  {
    section: "realizing",
    title: "Tocqueville and a New Science of Politics",
    author: "Bradley J. Birzer",
    date: "September 2020 (republished July 28, 2024)",
    year: 2020,
    kind: "Essay",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2024/07/tocqueville-new-science-politics-bradley-birzer.html"
  },
  {
    section: "realizing",
    title: "Remembering Michael Oakeshott",
    author: "Daniel McCarthy",
    date: "November 2022",
    year: 2022,
    kind: "Essay",
    source: "Chronicles",
    url: "https://chroniclesmagazine.org/remembering-the-right/remembering-michael-oakeshott/"
  },
  {
    section: "realizing",
    title: "Society: A Community of Souls",
    author: "Frank Filocomo",
    date: "November 27, 2022",
    year: 2022,
    kind: "Essay",
    source: "Russell Kirk Center",
    url: "https://kirkcenter.org/essays/society-a-community-of-souls/"
  },
  {
    section: "realizing",
    title: "Eric Voegelin and Hannah Arendt",
    author: "Dr. Peter Baehr",
    date: "April 28, 2023",
    year: 2023,
    kind: "Video",
    source: "Eric Voegelin Institute (YouTube)",
    url: "https://www.youtube.com/watch?v=58XcGMuqY_U"
  },
  {
    section: "realizing",
    title: "Edmund Burke: Old Whig",
    author: "Linda C. Raeder",
    date: "January 11, 2024",
    year: 2024,
    kind: "Essay",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2024/01/edmund-burke-old-whig-linda-c-raeder.html"
  },
  {
    section: "realizing",
    title: "Robert A. Taft",
    author: "Tom Woods",
    date: "October 1, 2024",
    year: 2024,
    kind: "Essay",
    note: "“Mr. Republican” was the last of his kind: interventionist at home but not abroad.",
    source: "Modern Age",
    url: "https://modernagejournal.com/robert-a-taft/245080/"
  },
  {
    section: "realizing",
    title: "Irving Babbitt",
    author: "J. David Hoeveler, Jr.",
    date: "December 10, 2024",
    year: 2024,
    kind: "Essay",
    note: "A major voice of classic conservatism in the Burkean tradition.",
    source: "Modern Age",
    url: "https://modernagejournal.com/irving-babbitt/244741/"
  },
  {
    section: "realizing",
    title: "Zora Neale Hurston and the Fate of the Black Conservative",
    author: "Christopher J. Scalia",
    date: "May 15, 2025",
    year: 2025,
    kind: "Essay",
    source: "AEI",
    url: "https://www.aei.org/commentary/zora-neale-hurston-and-the-fate-of-the-black-conservative/"
  },
  {
    section: "realizing",
    title: "The Conservative Thinker Who Saw What We Were Losing: Russell Kirk",
    author: "Dr. Luke Torrisi",
    date: "April 14, 2026",
    year: 2026,
    kind: "Video",
    source: "Generation Australia (YouTube)",
    url: "https://www.youtube.com/watch?v=Frw8fhdDKd4"
  },
  {
    section: "realizing",
    title: "Joe Sobran, Recovered From the Ashes",
    author: "Michael Warren Davis",
    date: "February 8, 2018",
    year: 2018,
    kind: "Essay",
    note: "The conservative great tied himself to a stake and lit a match. Davis argues that Sobran's books still repay reading, above all on abortion and limited government.",
    source: "The American Conservative",
    url: "https://www.theamericanconservative.com/joe-sobran-recovered-from-the-ashes/"
  },
  {
    section: "realizing",
    title: "Knowledge and Decisions",
    book: true,
    author: "Thomas Sowell",
    date: "1980",
    year: 1980,
    kind: "Book",
    note: "How knowledge scattered among millions of people is brought to bear on decisions through prices, traditions, and institutions, and what is lost when the decisions are moved to those who lack it.",
    source: "Internet Archive",
    url: "https://archive.org/details/knowledgedecisio00sowe_0"
  },
  {
    section: "realizing",
    title: "A Conflict of Visions: Ideological Origins of Political Struggles",
    book: true,
    author: "Thomas Sowell",
    date: "1987 (revised 2007)",
    year: 1987,
    kind: "Book",
    note: "The constrained and the unconstrained visions of human nature, and how they divide thinkers from Burke and Smith to Godwin and Rousseau on equality, power, and justice. Full text on this site.",
    onsite: "conflict-of-visions"
  },
  {
    section: "realizing",
    title: "Basic Economics: A Common Sense Guide to the Economy",
    book: true,
    author: "Thomas Sowell",
    date: "2000",
    year: 2000,
    kind: "Book",
    note: "Economics for the general reader, in plain English and without graphs or equations: prices, markets, money, trade, and the costs of ignoring them. Full text on this site.",
    onsite: "basic-economics"
  },
  {
    section: "realizing",
    title: "Black Rednecks and White Liberals",
    book: true,
    author: "Thomas Sowell",
    date: "2005",
    year: 2005,
    kind: "Book",
    note: "Essays tracing ghetto culture to the cracker culture of the British borderlands and the American South, alongside essays on middleman minorities, slavery, and German and Jewish history.",
    source: "Internet Archive",
    url: "https://archive.org/details/blackredneckswhi0000sowe"
  },
  {
    section: "realizing",
    title: "Economic Facts and Fallacies",
    book: true,
    author: "Thomas Sowell",
    date: "2008",
    year: 2008,
    kind: "Book",
    note: "Common beliefs about cities, income, gender, academia, race, and the Third World, tested against the evidence.",
    source: "Internet Archive",
    url: "https://archive.org/details/economicfactsfal0000sowe"
  },
  {
    section: "realizing",
    title: "Confessions of a Mask",
    book: true,
    author: "Yukio Mishima",
    date: "1949",
    year: 1949,
    kind: "Book",
    note: "His second novel, which made his name: a young man in wartime Japan learns to live behind a mask of propriety. Translated by Meredith Weatherby.",
    source: "Internet Archive",
    url: "https://archive.org/details/confessionsofmas00mish"
  },
  {
    section: "realizing",
    title: "The Temple of the Golden Pavilion",
    book: true,
    author: "Yukio Mishima",
    date: "1956",
    year: 1956,
    kind: "Book",
    note: "A stammering acolyte, obsessed with the beauty of Kyoto’s Golden Pavilion, comes to believe he must burn it; drawn from the arson of 1950. Translated by Ivan Morris.",
    source: "Internet Archive",
    url: "https://archive.org/details/templeofgoldenp00mish"
  },
  {
    section: "realizing",
    title: "The Sailor Who Fell from Grace with the Sea",
    book: true,
    author: "Yukio Mishima",
    date: "1963",
    year: 1963,
    kind: "Book",
    note: "A band of boys who scorn the adult world turn on the sailor who gives up the sea to marry one boy’s mother. Translated by John Nathan.",
    source: "Internet Archive",
    url: "https://archive.org/details/sailorwhofellfro0000mish"
  },
  {
    section: "realizing",
    title: "Sun and Steel",
    book: true,
    author: "Yukio Mishima",
    date: "1968",
    year: 1968,
    kind: "Book",
    note: "His testament on words and the body, art and action, and the ideal of a beautiful death, with the epilogue “F104” and the poem “Icarus.” Translated by John Bester. Full text on this site.",
    onsite: "sun-and-steel"
  },
  {
    section: "realizing",
    title: "Spring Snow",
    book: true,
    author: "Yukio Mishima",
    date: "1969",
    year: 1969,
    kind: "Book",
    note: "The first novel of The Sea of Fertility: a doomed love among the aristocracy of Tokyo in 1912, watched by the hero’s friend Honda. Translated by Michael Gallagher.",
    source: "Internet Archive",
    url: "https://archive.org/details/springsnowtransl00mish"
  },
  {
    section: "realizing",
    title: "Runaway Horses",
    book: true,
    author: "Yukio Mishima",
    date: "1969",
    year: 1969,
    kind: "Book",
    note: "The second novel of The Sea of Fertility: in the 1930s a young rightist, perhaps his friend reborn, plots a rising against the corrupt. Translated by Michael Gallagher.",
    source: "Internet Archive",
    url: "https://archive.org/details/runawayhorses00mish_0"
  },
  {
    section: "realizing",
    title: "The Temple of Dawn",
    book: true,
    author: "Yukio Mishima",
    date: "1970",
    year: 1970,
    kind: "Book",
    note: "The third novel of The Sea of Fertility: Honda, now a wealthy lawyer, follows the reincarnation through Thailand and India and into postwar Japan. Translated by E. Dale Saunders and Cecilia Segawa Seigle.",
    source: "Internet Archive",
    url: "https://archive.org/details/templeofdawn0000mish_z0h8"
  },
  {
    section: "realizing",
    title: "The Decay of the Angel",
    book: true,
    author: "Yukio Mishima",
    date: "1971",
    year: 1971,
    kind: "Book",
    note: "The last novel of The Sea of Fertility, finished on the day of his death: the aged Honda adopts an orphan he believes to be the soul’s latest incarnation. Translated by Edward G. Seidensticker.",
    source: "Internet Archive",
    url: "https://archive.org/details/decayofangel00yuki"
  },
  {
    section: "realizing",
    title: "Mishima: The Last Debate",
    author: "Keisuke Toyoshima",
    date: "2020",
    year: 2020,
    kind: "Video",
    note: "Keisuke Toyoshima’s documentary on Mishima’s debate with a thousand radical students at the University of Tokyo in May 1969, from newly restored footage.",
    source: "Apple TV",
    url: "https://tv.apple.com/us/movie/mishima-the-last-debate/umc.cmc.380hpj3jchci2uj13nlrcx8lq"
  },
  {
    section: "realizing",
    title: "Five Essays from the National Gazette",
    author: "James Madison",
    date: "December 1791 – February 1792",
    year: 1791,
    kind: "Essay",
    note: "Madison’s unsigned essays for Freneau’s paper, gathered in one compilation: “Consolidation,” “Public Opinion,” “Charters,” “Universal Peace,” and “Government of the United States.” Full text on this site.",
    onsite: "madison-national-gazette"
  },
  {
    section: "realizing",
    title: "Memorial and Remonstrance Against Religious Assessments",
    author: "James Madison",
    date: "1785",
    year: 1785,
    kind: "Document",
    note: "Madison’s fifteen-point petition against Virginia’s proposed tax for teachers of the Christian religion: religion “can be directed only by reason and conviction, not by force or violence.” Full text on this site.",
    onsite: "memorial-and-remonstrance"
  },
  {
    section: "realizing",
    title: "Letter to Daniel Webster on Nullification and Secession",
    author: "James Madison",
    date: "March 15, 1833",
    year: 1833,
    kind: "Letter",
    note: "The aged Madison thanks Webster for his speech against nullification and separates a claimed right to secede at will from the right of revolution against intolerable oppression. Full text on this site.",
    onsite: "madison-to-webster"
  },
  {
    section: "realizing",
    title: "Tocqueville on Socialism",
    author: "Alexis de Tocqueville",
    date: "September 12, 1848",
    year: 1848,
    kind: "Speech",
    note: "Tocqueville’s speech to the Constituent Assembly against the “right to work”: socialism, he argues, is “simply a new system of serfdom,” and the February Revolution must be Christian and democratic, not socialist. Translated by Ronald Hamowy. Full text on this site.",
    onsite: "tocqueville-on-socialism"
  },
  {
    section: "realizing",
    title: "Tocqueville in the Gutter",
    author: "Helen Andrews",
    date: "January 2017",
    year: 2017,
    kind: "Review",
    note: "A review of James Poulos’s The Art of Being Free that asks whether Tocqueville can still speak to an America that has lost the qualities he celebrated. From First Things. Full text on this site.",
    onsite: "tocqueville-in-the-gutter"
  },
  {
    section: "realizing",
    title: "Tocqueville in Arabia",
    author: "Joshua Mitchell",
    date: "September 17, 2014",
    year: 2014,
    kind: "Essay",
    note: "Why democracy will come to the Middle East only when family and tribe loosen their hold, read through Tocqueville’s account of the passage from the aristocratic to the democratic age. From First Things. Full text on this site.",
    onsite: "tocqueville-in-arabia"
  },
  {
    section: "realizing",
    title: "Redeeming Liberty: Tocqueville on the Omnipresent Threat of Democratic Pantheism",
    author: "Aurelian Craiutu",
    date: "August 15, 2012",
    year: 2012,
    kind: "Essay",
    note: "Craiutu on Tocqueville’s new science of politics, his rejection of determinism, and the danger that democratic peoples will lose faith in their own freedom. From Law & Liberty. Full text on this site.",
    onsite: "craiutu-democratic-pantheism"
  },
  {
    section: "realizing",
    title: "The Relation Between Civic Society and Newspapers in the Writings of Alexis de Tocqueville and Robert Putnam",
    author: "Steve Hoenisch",
    date: "1996 (revised 2005)",
    year: 1996,
    kind: "Essay",
    note: "Tests Tocqueville’s observations on associations, newspapers, and equality of condition against Robert Putnam’s studies of civic life in Italy and the United States. Full text on this site.",
    onsite: "hoenisch-civic-society"
  },
  {
    section: "realizing",
    title: "We the People: The Economic Origins of the Constitution",
    book: true,
    author: "Forrest McDonald",
    date: "1958",
    year: 1958,
    kind: "Book",
    note: "McDonald’s state-by-state test of Charles Beard’s economic interpretation of the Constitution, which finds that the evidence does not bear Beard out.",
    source: "Internet Archive",
    url: "https://archive.org/details/wepeopleeconomic0000mcdo_z0q3"
  },
  {
    section: "realizing",
    title: "E Pluribus Unum: The Formation of the American Republic, 1776–1790",
    book: true,
    author: "Forrest McDonald",
    date: "1965",
    year: 1965,
    kind: "Book",
    note: "A narrative of the years from Independence to the new federal government, told through the interests, rivalries, and bargains of the states and the men who led them.",
    source: "Internet Archive",
    url: "https://archive.org/details/epluribusunumfor00mcdo"
  },
  {
    section: "realizing",
    title: "Novus Ordo Seclorum: The Intellectual Origins of the Constitution",
    book: true,
    author: "Forrest McDonald",
    date: "1985",
    year: 1985,
    kind: "Book",
    note: "The ideas the Framers brought to Philadelphia, from English law and political economy to classical republicanism, and how they shaped the Constitution.",
    source: "Internet Archive",
    url: "https://archive.org/details/novusordosecloru0000mcdo"
  },
  {
    section: "realizing",
    title: "The American Presidency: An Intellectual History",
    book: true,
    author: "Forrest McDonald",
    date: "1994",
    year: 1994,
    kind: "Book",
    note: "A history of the presidency from its English and colonial roots through the Framers’ design to the modern office.",
    source: "Internet Archive",
    url: "https://archive.org/details/americanpresiden00forr"
  },
  {
    section: "realizing",
    title: "The Virtue of Nationalism",
    book: true,
    author: "Yoram Hazony",
    date: "September 4, 2018",
    year: 2018,
    kind: "Book",
    note: "Hazony’s case for a world of independent, self-governing nations against the imperial ambition of universal political orders, from the Hebrew Bible and the Protestant nations of early modern Europe to the European Union. Winner of ISI’s Paolucci Book Award.",
    source: "Basic Books",
    url: "https://www.hachettebookgroup.com/titles/yoram-hazony/the-virtue-of-nationalism/9781541645370/"
  },
  {
    section: "realizing",
    title: "Conservatism: A Rediscovery",
    book: true,
    author: "Yoram Hazony",
    date: "May 17, 2022",
    year: 2022,
    kind: "Book",
    note: "Hazony argues that Anglo-American conservatism is not classical liberalism but a distinct tradition, traced from English common law through the American Founding, and sets out the principles of national conservatism.",
    source: "Regnery Gateway",
    url: "https://www.simonandschuster.com/books/Conservatism/Yoram-Hazony/9781684511105"
  },
  {
    section: "realizing",
    title: "Introducing the Contract with America",
    author: "Newt Gingrich",
    date: "September 22, 1994",
    year: 1994,
    kind: "Speech",
    note: "Gingrich’s House speech, five days before the Capitol steps signing, reading out the Contract’s ten bills, from the balanced budget amendment and welfare reform to term limits, and calling for a campaign of ideas. Excerpt from the Congressional Record. Full text on this site.",
    onsite: "contract-with-america"
  },
  {
    section: "realizing",
    title: "A Republic, Not an Empire: Reclaiming America’s Destiny",
    book: true,
    author: "Pat Buchanan",
    date: "1999",
    year: 1999,
    kind: "Book",
    note: "Buchanan’s case for a noninterventionist foreign policy: a history of American statecraft from the Founders’ warnings against entangling alliances, arguing that the United States should defend its own interests rather than police the world.",
    source: "Internet Archive",
    url: "https://archive.org/details/republicnotempir00buch"
  },
  {
    section: "realizing",
    title: "The Death of the West: How Dying Populations and Immigrant Invasions Imperil Our Country and Civilization",
    book: true,
    author: "Pat Buchanan",
    date: "2002",
    year: 2002,
    kind: "Book",
    note: "Buchanan on falling birthrates in the Western nations, mass immigration, and the cultural revolution of the 1960s, and what he sees as the threat they pose to Western civilization. Full text on this site.",
    onsite: "death-of-the-west"
  },
  {
    section: "realizing",
    title: "Where the Right Went Wrong: How Neoconservatives Subverted the Reagan Revolution and Hijacked the Bush Presidency",
    book: true,
    author: "Pat Buchanan",
    date: "2004",
    year: 2004,
    kind: "Book",
    note: "A conservative indictment of the Bush years: the Iraq War, free-trade deficits, open borders, and the growth of government, which Buchanan blames on neoconservative influence over the Republican Party.",
    source: "Internet Archive",
    url: "https://archive.org/details/whererightwentwr00buch"
  },
  {
    section: "realizing",
    title: "State of Emergency: The Third World Invasion and Conquest of America",
    book: true,
    author: "Pat Buchanan",
    date: "2006",
    year: 2006,
    kind: "Book",
    note: "Buchanan’s argument for restricting immigration and securing the southern border, on the grounds that mass immigration threatens American national identity and cohesion.",
    source: "Internet Archive",
    url: "https://archive.org/details/stateofemergency00buch"
  },
  {
    section: "realizing",
    title: "Suicide of a Superpower: Will America Survive to 2025?",
    book: true,
    author: "Pat Buchanan",
    date: "2011",
    year: 2011,
    kind: "Book",
    note: "Buchanan on what he sees as America’s decline: the loss of shared faith, culture, and identity, mounting debt, and the breakup of the nation into competing groups.",
    source: "Internet Archive",
    url: "https://archive.org/details/suicideofsuperpo0000buch"
  },
  {
    section: "realizing",
    title: "Conservative Votes, Liberal Victories: Why the Right Has Failed",
    book: true,
    author: "Pat Buchanan",
    date: "1975",
    year: 1975,
    kind: "Book",
    note: "Written after Buchanan left the Nixon White House: why the conservative majority that elected Nixon in a landslide in 1972 saw so few of its policies carried out, and how the Right might turn its votes into victories.",
    source: "Internet Archive",
    url: "https://archive.org/details/conservativevote0000buch"
  },
  {
    section: "realizing",
    title: "The Sharon Statement",
    author: "M. Stanton Evans",
    date: "September 11, 1960",
    year: 1960,
    kind: "Document",
    note: "The founding creed of Young Americans for Freedom, drafted by M. Stanton Evans and adopted by about one hundred young conservatives at William F. Buckley Jr.’s family home in Sharon, Connecticut: free will, limited constitutional government, the market economy, and victory over Communism. Full text on this site.",
    onsite: "sharon-statement"
  },
  {
    section: "realizing",
    title: "Democracy and the Ethical Life: A Philosophy of Politics and Community",
    book: true,
    author: "Claes G. Ryn",
    date: "1978 (second edition, 1990)",
    year: 1978,
    kind: "Book",
    note: "Ryn distinguishes constitutional democracy, resting on moral restraint and community, from plebiscitary democracy, which follows the momentary will of the majority, with a critique of Rousseau’s general will.",
    source: "Internet Archive",
    url: "https://archive.org/details/democracyethical00rync"
  },
  {
    section: "realizing",
    title: "How Conservatives Failed ‘The Culture’",
    author: "Claes G. Ryn",
    date: "Winter 1996",
    year: 1996,
    kind: "Essay",
    note: "From Modern Age: many intellectual conservatives, Ryn argues, have a thinly veiled disdain for philosophy and the arts, and so left the culture that shapes society to their opponents. Full text on this site.",
    onsite: "ryn-conservatives-failed-the-culture"
  },
  {
    section: "realizing",
    title: "Will, Imagination, and Reason: Babbitt, Croce and the Problem of Reality",
    book: true,
    author: "Claes G. Ryn",
    date: "1997 (first edition, 1986)",
    year: 1997,
    kind: "Book",
    note: "Ryn’s account of how will and imagination together shape our basic outlook on life, and how reason draws on them, drawing on Irving Babbitt and Benedetto Croce.",
    source: "Routledge",
    url: "https://www.routledge.com/Will-Imagination-and-Reason-Babbitt-Croce-and-the-Problem-of-Reality/Ryn/p/book/9781560009184"
  },
  {
    section: "realizing",
    title: "The Politics of Transcendence: The Pretentious Passivity of Platonic Idealism",
    author: "Claes G. Ryn",
    date: "1999",
    year: 1999,
    kind: "Essay",
    note: "From Humanitas: Ryn argues that Plato’s political idealism, which measures politics against an unattainable perfection, has fostered a lasting misunderstanding of moral good in politics. Full text on this site.",
    onsite: "ryn-politics-of-transcendence"
  },
  {
    section: "realizing",
    title: "A Broader, Subtler View of Power",
    author: "Claes G. Ryn",
    date: "2001",
    year: 2001,
    kind: "Essay",
    note: "Ryn’s reply to Paul Gottfried in Humanitas, arguing that power is more than government coercion and that culture and ideas shape a society more deeply than political elites do. Full text on this site.",
    onsite: "ryn-broader-subtler-view-of-power"
  },
  {
    section: "realizing",
    title: "America the Virtuous: The Crisis of Democracy and the Quest for Empire",
    book: true,
    author: "Claes G. Ryn",
    date: "2003",
    year: 2003,
    kind: "Book",
    note: "Ryn traces the drive to remake the world in America’s image to a ‘new Jacobinism’ reminiscent of revolutionary France, and calls for a moral realism in its place.",
    source: "Routledge",
    url: "https://www.routledge.com/America-the-Virtuous-The-Crisis-of-Democracy-and-the-Quest-for-Empire/Ryn/p/book/9781412813310"
  },
  {
    section: "realizing",
    title: "A Common Human Ground: Universality and Particularity in a Multicultural World",
    book: true,
    author: "Claes G. Ryn",
    date: "2003",
    year: 2003,
    kind: "Book",
    note: "Based on Ryn’s lectures at Beijing University in 2000: peace between peoples and cultures has moral and cultural preconditions, and universality and particularity can strengthen each other.",
    source: "Project MUSE",
    url: "https://muse.jhu.edu/book/66910"
  },
  {
    section: "realizing",
    title: "The Failure of American Conservatism & the Road Not Taken",
    author: "Claes G. Ryn",
    date: "March 2023",
    year: 2023,
    kind: "Essay",
    note: "Ryn on why the postwar conservative movement, preoccupied with politics, neglected philosophy, the arts, and culture, and the road it might have taken with Irving Babbitt.",
    source: "The Imaginative Conservative",
    url: "https://theimaginativeconservative.org/2023/03/failure-american-conservatism-road-not-taken-claes-ryn.html"
  },
  {
      "section": "realizing",
      "title": "Literature and the American College: Essays in Defense of the Humanities",
      "book": true,
      "author": "Irving Babbitt",
      "date": "1908",
      "year": 1908,
      "kind": "Book",
      "note": "Babbitt’s first book and the manifesto of the New Humanism: humanism as a discipline of balance and selection, set against the humanitarianism of Bacon and Rousseau, with a defense of the classics and the old college ideal. Full text on this site.",
      "onsite": "literature-and-the-american-college"
  },
  {
      "section": "realizing",
      "title": "The New Laokoon: An Essay on the Confusion of the Arts",
      "book": true,
      "author": "Irving Babbitt",
      "date": "1910",
      "year": 1910,
      "kind": "Book",
      "note": "Babbitt on the romantic confusion of the arts since Lessing’s Laokoon: poetry that tries to paint, prose that tries to be music, and the loss of standards and form. Full text on this site.",
      "onsite": "new-laokoon"
  },
  {
      "section": "realizing",
      "title": "Rousseau and Romanticism",
      "book": true,
      "author": "Irving Babbitt",
      "date": "1919",
      "year": 1919,
      "kind": "Book",
      "note": "Babbitt’s fullest attack on the romantic movement from Rousseau on, its cult of genius, feeling, and revery, and his case for a positive and critical humanism built on the ‘inner check.’ Full text on this site.",
      "onsite": "rousseau-and-romanticism"
  },
  {
      "section": "realizing",
      "title": "Democracy and Leadership",
      "book": true,
      "author": "Irving Babbitt",
      "date": "1924",
      "year": 1924,
      "kind": "Book",
      "note": "Babbitt’s political book: a free society depends on leaders and citizens who practice the ‘inner check,’ and without it democracy drifts toward imperialism. Includes his chapter on Burke and the moral imagination. Full text on this site.",
      "onsite": "democracy-and-leadership"
  },
  {
      "section": "realizing",
      "title": "Two Cheers for Capitalism",
      "book": true,
      "author": "Irving Kristol",
      "date": "1978",
      "year": 1978,
      "kind": "Book",
      "note": "Kristol’s essays on corporate capitalism, the “new class” of intellectuals and bureaucrats hostile to business, and why bourgeois capitalism deserves two cheers but not three.",
      "source": "Internet Archive",
      "url": "https://archive.org/details/twocheersforcapi00irvi"
  },
  {
      "section": "realizing",
      "title": "Neoconservatism: The Autobiography of an Idea",
      "book": true,
      "author": "Irving Kristol",
      "date": "1995",
      "year": 1995,
      "kind": "Book",
      "note": "Kristol’s own selection of his essays, with an autobiographical memoir tracing his path from Trotskyist youth to the “godfather” of neoconservatism.",
      "source": "Internet Archive",
      "url": "https://archive.org/details/neoconservatisma00kris"
  },
  {
      "section": "realizing",
      "title": "The Neoconservative Persuasion: Selected Essays, 1942–2009",
      "book": true,
      "author": "Irving Kristol",
      "date": "2011",
      "year": 2011,
      "kind": "Book",
      "note": "A posthumous collection, introduced by Gertrude Himmelfarb, of essays spanning Kristol’s career, most of them never before gathered in a book.",
      "source": "Internet Archive",
      "url": "https://archive.org/details/isbn_9780465022236"
  },
  {
      "section": "realizing",
      "title": "The Welfare State’s Spiritual Crisis",
      "author": "Irving Kristol",
      "date": "February 3, 1997",
      "year": 1997,
      "kind": "Essay",
      "note": "Kristol on the deepest crisis of the welfare state: a spiritual one, in which security replaces self-government and the citizen becomes a subject. Full text on this site.",
      "onsite": "kristol-welfare-states-spiritual-crisis"
  },
  {
      "section": "realizing",
      "title": "The Emerging American Imperium",
      "author": "Irving Kristol",
      "date": "August 18, 1997",
      "year": 1997,
      "kind": "Essay",
      "note": "Kristol on how the United States slid, almost absent-mindedly, into an “imperium” over Europe, Latin America, and Southeast Asia, and on its thin moral substance. Full text on this site.",
      "onsite": "kristol-emerging-american-imperium"
  },
  {
      "section": "realizing",
      "title": "A Choice Not an Echo: The Inside Story of How American Presidents Are Chosen",
      "book": true,
      "author": "Phyllis Schlafly",
      "date": "1964",
      "year": 1964,
      "kind": "Book",
      "note": "Schlafly’s self-published case that a few “secret kingmakers” chose the Republican nominee from 1936 to 1960, and her call for a real choice in Barry Goldwater. Millions of copies circulated before the 1964 convention. Full text on this site.",
      "onsite": "a-choice-not-an-echo"
  },
  {
      "section": "realizing",
      "title": "The Power of the Positive Woman",
      "book": true,
      "author": "Phyllis Schlafly",
      "date": "1977",
      "year": 1977,
      "kind": "Book",
      "note": "Schlafly’s answer to the women’s liberation movement, written during her campaign against the Equal Rights Amendment: a defense of marriage, motherhood, and the differences between the sexes.",
      "source": "Internet Archive",
      "url": "https://archive.org/details/powerofpositive00schl"
  },
  {
      "section": "realizing",
      "title": "The Life of Cato the Elder",
      "author": "Plutarch",
      "date": "c. A.D. 100",
      "year": 100,
      "kind": "Biography",
      "note": "Plutarch’s life of Cato the Elder from the Parallel Lives, in Bernadotte Perrin’s Loeb translation (1914): the frugal farmer-soldier, the severe censor, and the senator who called for Carthage’s destruction. Full text on this site.",
      "onsite": "plutarch-cato-the-elder"
  },
  {
      "section": "realizing",
      "title": "Confucianism: The Conservatism of the East",
      "author": "Jonathan Chaves",
      "date": "August 30, 2021",
      "year": 2021,
      "kind": "Essay",
      "note": "Chaves finds in Confucius and his tradition the marks of Kirk’s conservatism: a transcendent moral order, reverence for inherited custom, and social order grounded in personal cultivation. First published in the Intercollegiate Review (2003).",
      "source": "The Imaginative Conservative",
      "url": "https://theimaginativeconservative.org/2021/08/confucianism-conservatism-east-jonathan-chaves.html"
  },
  {
      "section": "realizing",
      "title": "The Life of Cato the Younger",
      "author": "Plutarch",
      "date": "c. A.D. 100",
      "year": 100,
      "kind": "Biography",
      "note": "Plutarch’s life of Cato the Younger from the Parallel Lives, in Bernadotte Perrin’s Loeb translation (1919): the Stoic senator who stood against Pompey and Caesar and died at Utica rather than accept Caesar’s mercy. Full text on this site.",
      "onsite": "plutarch-cato-the-younger"
  },
  {
      "section": "realizing",
      "title": "The Danger of Philosophy",
      "author": "Daniel McCarthy",
      "date": "February 20, 2024",
      "year": 2024,
      "kind": "Essay",
      "note": "McCarthy on philosophy’s threat to a republic when it turns to endless questioning, with Cato the Elder’s warning against the Greek philosophers and Cato the Younger’s stand against Caesar as Roman touchstones, and Burke’s grounding in history as the remedy.",
      "source": "Modern Age",
      "url": "https://modernagejournal.com/the-danger-of-philosophy/235773/"
  },
{
    "section": "realizing",
    "title": "The City of God, Volume I",
    "book": true,
    "author": "Saint Augustine of Hippo",
    "date": "413–426 (translated by Marcus Dods and others, 1871)",
    "year": 413,
    "kind": "Book",
    "note": "Written after the Goths sacked Rome in 410: Augustine answers the pagans who blamed Christianity, reviews Rome's calamities and the worship of its gods, weighs Varro and the Platonists, and begins the history of the two cities with the creation and the fall of the angels. Books I–XIII, full text of Dods's translation on this site.",
    "onsite": "city-of-god-1"
},
{
    "section": "realizing",
    "title": "The City of God, Volume II",
    "book": true,
    "author": "Saint Augustine of Hippo",
    "date": "413–426 (translated by Marcus Dods and others, 1871)",
    "year": 413,
    "kind": "Book",
    "note": "The two cities, the earthly founded on love of self and the heavenly on love of God, traced from Cain and Abel through Israel and Rome to their ends: the peace each seeks, the last judgment, hell, and the eternal Sabbath of the saints. Books XIV–XXII, full text of Dods's translation on this site.",
    "onsite": "city-of-god-2"
},
{
    "section": "realizing",
    "title": "First Principles: Selections from the Speeches and Writings of Edmund Burke",
    "book": true,
    "author": "Edmund Burke",
    "date": "1756–1797 (selections 1911; ed. William H. Gross, 2024)",
    "year": 1911,
    "kind": "Book",
    "note": "Some three hundred short passages from Burke's speeches, letters, and writings, from taste and the sublime to party, the colonies, India, and the French Revolution, with an introductory essay. Lightly modernized and annotated by William H. Gross; full text on this site.",
    "onsite": "burke-first-principles"
},
{
    "section": "realizing",
    "title": "The Death and Life of Great American Cities",
    "book": true,
    "author": "Jane Jacobs",
    "date": "1961",
    "year": 1961,
    "kind": "Book",
    "note": "An attack on the city planning and urban renewal of its day: Jacobs shows how sidewalks, mixed uses, short blocks, and old buildings keep a city safe and alive, and how the planners' clean schemes destroyed the order they could not see. Full text on this site.",
    "onsite": "the-death-and-life-of-great-american-cities"
},
{
    "section": "realizing",
    "title": "The Economy of Cities",
    "book": true,
    "author": "Jane Jacobs",
    "date": "1969",
    "year": 1969,
    "kind": "Book",
    "note": "How cities grow by adding new work to old, and why economic life begins in cities rather than in the countryside.",
    "source": "Internet Archive",
    "url": "https://archive.org/details/economyofcities00jacorich"
},
{
    "section": "realizing",
    "title": "Systems of Survival: A Dialogue on the Moral Foundations of Commerce and Politics",
    "book": true,
    "author": "Jane Jacobs",
    "date": "1992",
    "year": 1992,
    "kind": "Book",
    "note": "A dialogue setting out two moral codes, the commercial and the guardian, each sound in its own sphere, and the corruption that follows when either is carried into the other's.",
    "source": "Internet Archive",
    "url": "https://archive.org/details/systemsofsurviva0000jaco"
},
{
    "section": "realizing",
    "title": "Dark Age Ahead",
    "book": true,
    "author": "Jane Jacobs",
    "date": "2004",
    "year": 2004,
    "kind": "Book",
    "note": "Jacobs's last book: five pillars of North American culture, from family and community to higher education and science, are decaying, and a culture that loses them may forget even that they existed.",
    "source": "Internet Archive",
    "url": "https://archive.org/details/darkageahead00jaco"
},
{
    "section": "realizing",
    "title": "Cobblestone Conservative",
    "author": "Austin Bramwell",
    "date": "October 5, 2011",
    "year": 2011,
    "kind": "Essay",
    "note": "How Jane Jacobs saved New York City's soul. On the fiftieth anniversary of The Death and Life of Great American Cities, Bramwell, an admirer though not an uncritical one, considers what conservatives can learn from her.",
    "source": "The American Conservative",
    "url": "https://www.theamericanconservative.com/cobblestone-conservative/"
},
{
    "section": "realizing",
    "title": "Heretics",
    "book": true,
    "author": "G. K. Chesterton",
    "date": "1905",
    "year": 1905,
    "kind": "Book",
    "note": "Chesterton takes on the leading minds of his day, Kipling, Shaw, Wells, and others, and argues that the modern refusal to hold any settled view of the universe is itself the great heresy. Full text on this site.",
    "onsite": "heretics"
},
{
    "section": "realizing",
    "title": "Orthodoxy",
    "book": true,
    "author": "G. K. Chesterton",
    "date": "1908",
    "year": 1908,
    "kind": "Book",
    "note": "The companion to Heretics: Chesterton's account of how he came, by his own road, to the Christian creed, and why he found in it the sanity, romance, and freedom that modern thought lacked. Full text on this site.",
    "onsite": "orthodoxy"
},
{
    "section": "realizing",
    "title": "The Everlasting Man",
    "book": true,
    "author": "G. K. Chesterton",
    "date": "1925",
    "year": 1925,
    "kind": "Book",
    "note": "An answer to H. G. Wells's Outline of History: man is no mere animal grown clever, and Christ no mere moral teacher grown into a legend; both stand apart from the evolutionary story told of them. Full text on this site.",
    "onsite": "the-everlasting-man"
},
{
    "section": "realizing",
    "title": "The Novels of G.K. Chesterton and C.S. Lewis",
    "author": "Joseph Pearce",
    "date": "July 19, 2013",
    "year": 2013,
    "kind": "Essay",
    "note": "Pearce surveys the fiction of the two great apologists and shows how their novels, as much as their arguments, answer nihilism, scientism, and the overreaching state.",
    "source": "The Imaginative Conservative",
    "url": "https://theimaginativeconservative.org/2013/07/the-novels-of-g-k-chesterton-and-c-s-lewis.html"
},
{
    "section": "realizing",
    "title": "Political Philosophy in the Age of Ideology",
    "author": "Ellis Sandoz",
    "date": "1973 (republished December 8, 2026)",
    "year": 1973,
    "kind": "Essay",
    "note": "From 1973: Voegelin read anew. Sandoz, Voegelin's student, on his teacher's recovery of political philosophy against the ideologies of the age; from the Summer 1973 issue of Modern Age.",
    "source": "Modern Age",
    "url": "https://modernagejournal.com/politicial-philosophy-in-the-age-of-ideology-voegelin-read-anew/228206/"
},
{
    "section": "realizing",
    "title": "Three Critics of the Enlightenment: Vico, Hamann, Herder",
    "book": true,
    "author": "Isaiah Berlin",
    "date": "2000",
    "year": 2000,
    "kind": "Book",
    "note": "Berlin's essays on Vico, Hamann, and Herder, edited by Henry Hardy: three thinkers who, against the Enlightenment's faith in universal reason, insisted on history, language, faith, and the plurality of cultures. At the Internet Archive (borrowing).",
    "source": "Internet Archive",
    "url": "https://archive.org/details/threecriticsofen0000berl_z2z0"
},
{
    "section": "realizing",
    "title": "Castlereagh: Enlightened Conservative",
    "author": "John Bew",
    "date": "November 2011",
    "year": 2011,
    "kind": "Essay",
    "note": "Bew, Castlereagh's biographer, asks why the statesman who did so much to settle Europe after Napoleon became one of the most hated figures in British and Irish politics, and argues that his mind was at once conservative and a product of the Enlightenment. History Today, vol. 61, no. 11 (subscription).",
    "source": "History Today",
    "url": "https://www.historytoday.com/archive/castlereagh-enlightened-conservative"
},
{
    "section": "realizing",
    "title": "The Man Who Put Europe in Order",
    "author": "Daniel Larison",
    "date": "April 12, 2013",
    "year": 2013,
    "kind": "Essay",
    "note": "Larison reviews John Bew's life of Castlereagh and finds, beneath the villain of the Romantic poets, a pragmatic realist who sought a stable European order and shunned ideological crusades.",
    "source": "The American Conservative",
    "url": "https://www.theamericanconservative.com/the-man-who-put-europe-in-order/"
},
{
    "section": "realizing",
    "title": "Political Confession of Faith",
    "author": "Prince Klemens von Metternich",
    "date": "December 1820",
    "year": 1820,
    "kind": "Memorandum",
    "note": "Metternich's secret memorandum for Tsar Alexander I, written at the Congress of Troppau: the revolutionary spirit springs from presumption, the pride of minds advancing faster than wisdom, and the monarchs must answer it by standing together for stable institutions, religion, and the laws in force. Excerpts, full text on this site.",
    "onsite": "confession-of-faith"
},
{
    "section": "realizing",
    "title": "Solid Strategy, Limited Vision",
    "author": "Srdja Trifkovic",
    "date": "August 2020",
    "year": 2020,
    "kind": "Essay",
    "note": "Trifkovic reviews Wolfram Siemann's Metternich: Strategist and Visionary, granting Metternich his mastery of Austria's defensive grand strategy but doubting that he was the visionary Siemann claims.",
    "source": "Chronicles",
    "url": "https://chroniclesmagazine.org/reviews/solid-strategy-limited-vision/"
},
{
    "section": "realizing",
    "title": "Terror and Decorum: Poems 1940–1948",
    "book": true,
    "author": "Peter Viereck",
    "date": "1948",
    "year": 1948,
    "kind": "Book",
    "note": "Viereck's first book of poems, published by Scribner, which won the Pulitzer Prize for Poetry in 1949. At the Internet Archive.",
    "source": "Internet Archive",
    "url": "https://archive.org/details/bwb_S0-BTN-566"
},
{
    "section": "realizing",
    "title": "Shame and Glory of the Intellectuals",
    "book": true,
    "author": "Peter Viereck",
    "date": "1953",
    "year": 1953,
    "kind": "Book",
    "note": "Viereck credits the intellectuals with their early stand against Nazism and charges them with their long blindness to Stalinism, and sets against both a conservatism of universal values; with satirical dialogues against \"Babbitt, Jr.\" Beacon Press. At the Internet Archive.",
    "source": "Internet Archive",
    "url": "https://archive.org/details/shamegloryofinte0000vier"
},
{
    "section": "realizing",
    "title": "The First Conservative",
    "author": "Tom Reiss",
    "date": "October 24, 2005",
    "year": 2005,
    "kind": "Essay",
    "note": "A profile of Peter Viereck, the poet who helped make \"conservative\" a respectable word in postwar America, and of how the movement he named left him behind.",
    "source": "The New Yorker",
    "url": "https://www.newyorker.com/magazine/2005/10/24/the-first-conservative"
}
];

// An entry with  onsite: "analects"  is reprinted on this site and opens in the reader.
window.ENTRIES.forEach(function (e) {
  if (e.onsite) { e.url = "reader.html?text=" + e.onsite; e.source = e.source || "this site"; }
});
window.isOnsite = function (e) { return !!e.onsite; };
window.yearLabel = function (y) { return y < 0 ? (-y) + " BC" : String(y); };
