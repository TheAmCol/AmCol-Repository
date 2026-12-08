"""Hand corrections for the 1838 Letters on the Spanish Inquisition, checked against the page images
of the Internet Archive scan (lettersonspanis00maisuoft). Each (old, new) must match exactly once
unless a count is given (0 = any number of times)."""

META = {
    "title": "Letters on the Spanish Inquisition",
    "author": "Joseph de Maistre",
    "language": "French",
    "translator": "John Fletcher, D.D.",
    "written": "written at Moscow in 1815; first published in French in 1822",
    "edition": "London: Keating, Dolman and Jones, 1838",
    "headnote": ("The text is the London edition of 1838, from the Internet Archive's scan. It is the Rev. John Fletcher's "
                 "English version, which sets the work out as five letters (the French has six) and renders it freely; "
                 "the Preface and the Notes and Illustrations after each letter are Fletcher's own. Scanning errors have "
                 "been corrected against the page images. Italics are not reproduced, and the old spaces before "
                 "semicolons, colons, and question marks are closed up. Pages 2 and 3, missing from the scan, were "
                 "transcribed from page images of the same edition."),
    "source": "https://archive.org/details/lettersonspanis00maisuoft",
    "sourceName": "Internet Archive",
    "cover": "images/covers/letters-on-the-inquisition.webp",
    "downloads": True,
}

KEEP = {'garnier', 'huc', 'ils', 'pape', 'philosophie', 'quo', 'ses', 'foi', 'slane', 'cach'}

# where each footnote is cited, in order
ANCHORS = [
    "satisfy nobody but themselves.",
    "in the year 1184:",
    "APOSTATE heretic;",
    "pretended CONFESSANT;",
    "Majesty’s Attorney-General.",
    "upon such testimony.",
    "than a Political Institution.”",
    "have so bitterly assailed it.",
    "exercised upon the Catholics.",
    "reproaches against him.",
    "every where, prevailed.",
    "wisdom, on the subject of the Inquisition.",
    "under the reigns of the Tudors.",
    "El Quemadero;",
    "Dant nomen quodlibet illi.”",
    "in the room of authority.",
    "during that of the “bloody Mary.”",
    "in so palpable a delusion.",
]

BODY = [
    ("Monsieur Le Comre, I nAvE had", "Monsieur Le Comte, I have had"),
    ("Monsieur LE Comre, In the natural", "Monsieur Le Comte, In the natural"),
    ("Monsieur Le Comre, WueEn you", "Monsieur Le Comte, When you"),
    ("—lf, in this country", "—If, in this country"),
    ("of it, arc not", "of it, are not"), ("the Count arc little", "the Count are little"),
    ("employed dy z¢,", "employed by it,"),
    ("“I/ est vrai, quoi gw on en dit,", "“Il est vrai, quoi qu’ on en dit,"),
    ("jusqw en 1783, Vhabitude,", "jusqu’ en 1783, l’habitude,"),
    ("composition.” (p)", "composition.” (D)"),
    ("the glolbc,", "the globe,"), ("“Jt is good", "“It is good"), ("Thus, lect mc just", "Thus, let me just"),
    ("It docs not appear \" quite", "It does not appear quite"),
    ("a leretic,", "a heretic,"), ("“a dloody,", "“a bloody,"), ("prcsumptions", "presumptions"),
    ("AvOsTATE heretic;'", "APOSTATE heretic;"),
    ("as i¢ thinks", "as it thinks"), ("Council -has the mght", "Council has the right"),
    ("of this tnbunal;", "of this tribunal;"), ("as Onze,", "as One,"),
    ("Gerinany", "Germany"), ("of the Inguisition.'", "of the Inquisition."),
    ("order.” (Dp).", "order.” (D)."), ("travellers. very traveller", "travellers. Every traveller"),
    ("ez officio", "ex officio"), ("Gods than Oné,", "Gods than One,"), ("Cranmecr", "Cranmer"),
    ("hesitated, cre he", "hesitated, ere he"),
    ("criminals dy fire!", "criminals by fire!"), ("“J¢ was a nun,", "“It was a nun,"),
    ("‘that zt was", "‘that it was"), ("inyredients", "ingredients"), ("proper, cither to", "proper, either to"),
    ("drinking wince.", "drinking wine."), ("—]Vell,’ remarked", "—“Well,” remarked"),
    ("procfs of vice", "proofs of vice"), ("a rav of", "a ray of"), ("was sa convinced", "was so convinced"),
    ("—Snuch, again,", "—Such, again,"), ("the yreatest number", "the greatest number"), ("Mcrindal", "Merindal"),
    ("executioner. Jn short,", "executioner. In short,"), ("the Srightful spectacle", "the frightful spectacle"),
    ("did szffice,", "did suffice,"), ("willing to sec,", "willing to see,"),
    ("Spain? vil, and nothing else but evi/.", "Spain? Evil, and nothing else but evil."),
    ("—obcdiencce to", "—obedience to"),
    ("‘Jntolerance.”", "Intolerance.”"), ("“fo do them", "“to do them"),
    ("‘il est certain, que ¢es chapitres,”", "“il est certain, que çes chapitres,”"),
    ("“rult sanguinem.”", "“vult sanguinem.”"), ("maintainetl", "maintained"), ("along with ull her", "along with all her"),
    ("“[dolaters,", "“Idolaters,"), ("intolerant Jrom its", "intolerant from its"),
    ("de celle-¢i lui", "de çelle-çi lui"), ("whom thev had", "whom they had"), ("his own properly?", "his own property?"),
    ("being wariting", "being wanting"),
    ("completely 1 irreconeileable", "completely irreconcileable"), ("is Ore,—precisely", "is One,—precisely"),
    ("cannot /olerate", "cannot tolerate"), ("“Deorum injurie,”", "“Deorum injuriæ,”"),
    ("of his hfe,", "of his life,"), ("second, “Tus,”", "second, “This,”"), ("us,—“Tus may", "us,—“This may"),
    ("Englishinan", "Englishman"), ("only ¢torrents of bloed;", "only torrents of blood;"), ("or condcemn,", "or condemn,"),
    ("“J¢ is,” replies", "“It is,” replies"), ("enjoys, 7¢ alone", "enjoys, it alone"), ("man docs not", "man does not"),
    ("Gibbon, arc neither", "Gibbon, are neither"), ("“¢he extreme", "“the extreme"), ("believe Jess.", "believe less."),
    ("Prelate,—“ScriprurAL;”", "Prelate,—“SCRIPTURAL;”"), ("Church,—rspreciaLLy", "Church,—ESPECIALLY"),
    ("“IVe have,’”’ says", "“We have,” says"),
    ("Jjust as", "just as"), ("considering thesé circumstances", "considering these circumstances"),
    ("epistle, hc exclaims", "epistle, he exclaims"), ("prophitic spirit.;", "prophetic spirit."),
    ("Jiterally", "literally"), ("“Jn this country,’", "“In this country,”"), ("long, Socinians. ‘In Fraurt,”’ they say, “gu’ils",
     "long, Socinians. “Il faut,” they say, “qu’ils"),
    ("€clairés", "éclairés"), ("Church:—bdecause", "Church:—because"),
    ("fitted Sor the", "fitted for the"), ("Verations", "Vexations"), ("pounds.—lIn short", "pounds.—In short"),
    ("in a bor.", "in a box."), ("every week, Jor a", "every week, for a"), 
    ("or connerion,", "or connexion,"), ("“It ts truly,”", "“It is truly,”"), ("—“[Voe.”", "—“Woe.”"),
    ("“OA! hearts", "“Oh! hearts"), ("\\Varner,", "Warner,"), ("that ef slaughter", "that of slaughter"),
    ("‘There arc persons,”", "“There are persons,”"), ("Stich, no doubt,", "Such, no doubt,"), ("quoque jfinem", "quoque finem"),
    ("are,—irc, I conceive", "are,—are, I conceive"), ("a lJarger,", "a larger,"),
    ("by them too beam.", "by them to a beam."),
    ("Mons'. Bourgoing", "Monsr. Bourgoing"), ('Mons". Bourgoing', "Monsr. Bourgoing"),
("bitterest cuemics.", "bitterest enemies."), ("a regu; mais, qu’ elle méme", "a reçu; mais, qu’ elle même"),
    ("couvert de-sang,", "couvert de sang,"), ("un peu sévére,", "un peu sévère,"),
    ("Marc-Ouréle, et Trajan, méloient,", "Marc-Aurèle, et Trajan, mêloient,"), ("le tréne a l’autel par des neeuds", "le trône a l’autel par des nœuds"),
    ("CONFESSANT;[3]?", "CONFESSANT;[3]") if False else ("pretended CONFESSANT;?", "pretended CONFESSANT;"),
    ("plus aisée a tromper; la plus difficile a détromper;", "plus aisée à tromper; la plus difficile à détromper;"),
    ("de bien,—a Toulouse, donna, avec lui, l’erample,", "de bien,—à Toulouse, donna, avec lui, l’example,"),
    ("nor ser.", "nor sex."), ("“fit, @abord,", "“fût, d’abord,"), ("destinée @ maintenir f Ordre, plus tét qua", "destinée à maintenir l’Ordre, plus tôt quà"),
    ("been allgwed", "been allowed"), ("and ineapacities,", "and incapacities,"), ("awful sentcnec.", "awful sentence."),
    ("Lutheran, anda Sacramentarian", "Lutheran, and a Sacramentarian"), ("inflicted secreély,", "inflicted secretly,"),
    ("the J udges,", "the Judges,"), ("in the civi/.", "in the civil."), ("his follow ers,", "his followers,"),
    ("period,—dut, those", "period,—but, those"), ("mountainhiyh", "mountain-high"), ("at all todo.", "at all to do."),
    ("perse‘cution", "persecution"), ("only one réligion,", "only one religion,"), ("daughter toaman,", "daughter to a man,"),
    ("heresy, and. sectarism", "heresy, and sectarism"), ("for disquelifying", "for disqualifying"),
    ("that, cre long,", "that, ere long,"), ("become, cre long,", "become, ere long,"), ("is thé natural", "is the natural"),
    ("de faire, bientét,", "de faire, bientôt,"), ("there isno way", "there is no way"),
    ("Under Eliz zabeth.", "Under Elizabeth."), ("&c.,—Dant nomen quodlibet illi.”’", "&c.,—“Dant nomen quodlibet illi.”"),
    ("Bonald,—a sublime work.”", "Bonald,—“a sublime work.”"),
    ("Inquisition,—% knowing well,”", "Inquisition,—“knowing well,”"), ("the Rev‘. traveller", "the Revd. traveller"),
]
BODY2 = [
    ("armed only “‘with the sword of the Spirit,—the word of God;’—", "armed only “with the sword of the Spirit,—the word of God;”—"),
    ("authority,—“‘are the prevailing, and damning, sins of the nation.’", "authority,—“are the prevailing, and damning, sins of the nation.”"),
    ("the Second, “‘there never existed", "the Second, “there never existed"), ("in practice, Intolerance.’—", "in PRACTICE, Intolerance.”—"),
    ("Reformation.” ‘The learned, and eloquent,", "Reformation.” The learned, and eloquent,"),
    ("Canon,—‘ne sont pas P Ouvrage du Concile", "Canon,—“ne sont pas l’Ouvrage du Conçile"),
    ("—achy should not we,", "—why should not we,"), ("in their blood?’ Zuinghus", "in their blood?” Zuinghus"),
    ("‘In Scotland, I need not", "In Scotland, I need not"),
    ("O’Driscol, “‘who has treated", "O’Driscol, “who has treated"), ("corrupted, every thing.’—Well,", "corrupted, every thing.”—Well,"),
    ("Reformation.” ‘These principles", "Reformation.” These principles"), ("par cela méme,", "par cela même,"),
    ("*“I Inguisition,” says M. Guizot", "“L’Inquisition,” says M. Guizot"),
    ("Arrer the supposition", "After the supposition"), ("Ir is to the injustice", "It is to the injustice"),
    ("Ir has been sufficiently", "It has been sufficiently"), ("Tue Instruments, and modes", "The Instruments, and modes"),
    ("TueERE is nothing", "There is nothing"), ("order to render 01 our religion", "order to render our religion"),
    ("own pleasure.”\"—Vol. iv.", "own pleasure.”—Vol. iv."), ("Count Polinitz’s Testimony", "Count Pollnitz’s Testimony"),
    ("another falsehood. (c)", "another falsehood. (C)"), ("mankind in general. (s)", "mankind in general. (B)"),
    ("of the Inquisition. (c).", "of the Inquisition. (C)"), ("peace, and order.” (D).", "peace, and order.” (D)"),
    ("who established it. (a)", "who established it. (A)"), ("read, and judge. (a).", "read, and judge. (A)"),
    ("and was hanged. (a).", "and was hanged. (A)"), ("history of the universe. (B).", "history of the universe. (B)"),
    ("Thirty-nine Articles. (c).", "Thirty-nine Articles. (C)"), ("the ancient Prévotal order", "the ancient Prévôtal order"),
    ("The Jews were,: at", "The Jews were, at"), ("little or no.credit", "little or no credit"), ("“du¢ all this", "“but all this"),
    ("candid, and_ enlightened", "candid, and enlightened"), ("for, a/l are not", "for, all are not"), ("<“Infidelity", "“Infidelity"),
    ("in their.accounts", "in their accounts"), ("of which.the following", "of which the following"),
 ("published ayainst", "published against"), ("Innocent III.’—", "Innocent III.”—"),
    ("quodlibet illi.”'", "quodlibet illi.”"),
    ("Lettres de Cachét", "Lettres de Cachet"), ("its religious Legislation.", "its religious legislation."),
    ("fanatics) respect neither", "fanatics) “respect neither"), ("England. He had been,” says Neal", "England. “He had been,” says Neal"),
    ("is this,—that the person accused", "is this,—“that the person accused"), ("interest. There is no wonder,”", "interest. “There is no wonder,”"),
    ("Black Book, in which abuses", "Black Book, “in which abuses"), ("country, he found his", "country, “he found his"),
    ("Bishops,—is a grievous", "Bishops,—“is a grievous"), ("remarks: Such was the conduct", "remarks: “Such was the conduct"),
    ("question,—whether she could", "question,—“whether she could"), ("writer,—the law was fully", "writer,—“the law was fully"),
    ("in his Lives of the Philipses,”", "in his “Lives of the Philipses,”"), ("says Godwin, the most execrable", "says Godwin, “the most execrable"),
    ("Catholic.... There were destroyed,”", "Catholic. . . . There were destroyed,”"), ("Commons, that all magistrates", "Commons, that “all magistrates"),
    ("Parnell,—If it is certain", "Parnell,—“If it is certain"), ("says Hume, were divided", "says Hume, “were divided"),
    ("say of them:—There, they club", "say of them:—“There, they club"), ("says to him: < It is much", "says to him: “It is much"),
    ("“J¢ belongs not", "“It belongs not"), ("alone in “Spain,", "alone in Spain,"),
    ("“‘Ihy,’ he called out, ‘if men", "“Why,” he called out, “if men"), ("say their historians, that, if", "say their historians, “that, if"),
    ("reign in* Ireland,", "reign in Ireland,"), ("—‘The Irish Roman Catholics,’’", "—“The Irish Roman Catholics,”"),
]

NOTES = {
    8: [("the belierer could", "the believer could"), ("themselves Jrom the", "themselves from the")],
    10: [("1] was conversing", "I was conversing")],
    15: [("“Qur Church,”", "“Our Church,”")],
    9: [("lay claiin to", "lay claim to"), ("of Literature.}—", "of Literature.)—")],
    14: [("should not ezist.", "should not exist.")],
    17: [("we are dividecd,", "we are divided,"), ("shall humblicr minds", "shall humbler minds")],
}

# Pages 2 and 3 of the 1838 edition are missing from the Internet Archive scan. They were transcribed by hand
# from page images of the same edition; the last paragraph runs on into page 4.
GAP_BEFORE = "and barbarity, should triumph"
GAP_TEXT = [
    "Certain modern unbelievers, the echoes of Protestant ignorance, and, illiberality, (A) have contended, that "
    "St. Dominic was the author, and founder, of the Inquisition: and for this reason, they have not failed declaiming "
    "against him with all the fury of their indignation. Now, the fact is, that St. Dominic, neither ever exercised any "
    "act of an Inquisitor; nor had he any thing to do with the Inquisition. The origin of the Inquisition is dated from "
    "the Council of Verona, in the year 1184: and the superintendence of it was confided to the order of the "
    "Dominicans, only in the year 1233, that is, at least twelve years after the death of St. Dominic.",
    "In the twelfth century, the heresy of the Manicheans, who, in our times, are better known under the name of "
    "Albigenses, appeared to threaten both the peace of the church, and the stability of the state. For the security, "
    "therefore, of both, it was deemed necessary to send among them certain ecclesiastical commissioners, to inquire "
    "after the guilty. These commissioners called themselves Inquisitors: and their institution was approved by "
    "Innocent the Third, in the year 1204. At first, the Dominicans acted, as delegates from the Pope, and his Legates. "
    "As the Inquisition was then but an appendage to their Preaching, they derived from this,—their principal "
    "function,—the name of the Preaching Friars, a name, which they have always retained. Like all institutions, which "
    "are destined to produce any great effects, the Inquisition was, by no means, in its commencement, the powerful "
    "instrument, which, subsequently, it became. These kinds of institutions, all of them, grow, and establish "
    "themselves, one knows not how. Called in, and introduced by circumstances, opinion, in the first instance, "
    "approves of them. Ere long, authority, sensible of the advantages, it may derive from them, sanctions them; and "
    "models them into form, and order. For these reasons, it is not an easy matter to assign the precisely fixed epoch "
    "of the Inquisition, which, from feeble beginnings, advanced gradually towards its full dimensions,—which is the "
    "case with every thing, that is destined to last. However, this is what may with confidence be asserted,—that the "
    "Inquisition, properly so called, with all its attributes, and in its real character,—was never legally "
    "established before the year 1233, in virtue of the Bull,—“Ille humani generis,” of Gregory the Ninth, addressed, "
    "April the 24th, to the Provincial of Toulouse. While, moreover, it is equally incontestable, that the first "
    "Inquisitors opposed no other arms to the growing heresy, save those of prayer, patience, and instruction. (B)",
    "Allow me, Sir, to make here just one passing observation;—It is this, that it is always wrong, and injudicious, "
    "to confound the character,—or if I may so express it,—the primitive, spirit, of any institution, with the "
    "changes, and variations, which circumstances, and the wants, and passions, of men, compel it to undergo, in the "
    "process of time. Of its own nature, the Inquisition is a good, mild, and conservative, tribunal. Such, in fact, "
    "is the universal, the unvarying, and the indelible, character of every ecclesiastical institution. Such, as you "
    "cannot but have observed, is the case at Rome: and such, also, you will equally find, is the case, wherever the "
    "church commands. But, should the civil power, adopting this institution, think proper for its own security to "
    "render it more severe, the Church then, in this case, is no longer responsible for it.",
    "Towards the end of the fifteenth century, the prevalence, and power, of the Jews were so great in Spain; and "
    "Judaism had, every where, spread, and fixed, its roots so deeply, as absolutely to threaten the destruction, both "
    "of the national religion, and of the national prosperity. “The riches of the Jews,” say the annals of that "
    "period, “their influence, their alliances with the most illustrious families of the monarchy, were "
    "circumstances, which rendered them infinitely formidable. They really formed a nation within a nation.”",
    "In addition to these dangers, resulting from the power, and influence, of the Jews, there came in, also, to "
    "augment them,—and to augment them frightfully,—the growth, and propagation, of Mahomitanism. The tree, in Spain, "
    "had been shivered and blown down; but its roots still lived. The question, therefore, was, to ascertain, whether "
    "there should still exist such a thing as a Spanish nation; or whether Judaism, and Islamism, should possess, and "
    "divide between themselves, its rich, and beautiful, provinces,—that is, whether superstition, despotism,",
]
GAP_NOTES = {2: ["Fleuri. Hist. Eccles. L. lxxiii. No. liv."]}   # new note 2, cited on page 2
