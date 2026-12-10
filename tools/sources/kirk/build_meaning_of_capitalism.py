"""Build texts/kirk-meaning-of-capitalism.js: Russell Kirk's "To the Point" column of May 1, 1963, as posted
by the Russell Kirk Center (Nov. 23, 2015). Two words the web copy runs together are separated."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
paras = [
    "Did you know that “capitalism” is a term coined by Karl Marx? Like most Marxist terms, it is loaded, and misleading to employ. So I never advocate or defend the abstraction called “capitalism”: rather, I favor a reasonably free economy, honest competition governed by moral principles, and the institution of private property.",
    "Marx argued that capitalists are men who have obtained control of the capital assets of society, and make a profit out of what should be the common wealth, exploiting the proletariat. He thought that capitalism would work its own destruction, for the most part, by excessive profits (making it impossible for the workers to buy), monopolistic consolidation, and wars caused by trade rivalries. By the twentieth century, he believed, society would be divided into two hostile classes; a tiny band of immensely rich capitalists, and the impoverished masses.",
    "But that has not happened. Instead, we have more “capitalists” than ever before, and less of a proletariat in the Marxist sense. Capital is this: goods used to produce other goods and services. Any civilized society must have capital; even savages must have some sort of primitive capital. Today the ownership of capital, in the West, is more widely distributed than ever before, chiefly through stocks, bonds, bank deposits, insurance policies, and occupier-owned houses. So in America, at least, the average man has become a capitalist.",
    "Yet it will not do to make “capitalism” the symbol of our civilization. A few years ago, two gentlemen published a slim volume called _The Capitalist Manifesto_, as an answer of sorts to Marxism. Their book did not catch the public’s fancy, nor did it deserve to. For civilized beings cannot live by capital alone. Religion, art, humane letters, and ordered freedom are more important than interest on investment—when one gets above the subsistence-level, anyway. One cannot refute Marx by becoming an inverted Marxist. It will not do to substitute a kind of capitalist-commissar for a communist commissar.",
    "Our American economic system, characterized by private ownership and competition, has been highly successful; yet it is not the great achievement of our civilization. There is no guarantee that a high standard of living will produce happiness or virtue. For Christian orthodoxy, poverty is a state peculiarly blessed, while riches bring temptation and heavy responsibility. Any society which prides itself upon its economic triumph grows complacent, slack, and eventually decadent. The rate of economic growth is no adequate index to the state of a nation.",
    "Marx was a thoroughgoing materialist—the worst aspect of his system. If we are only “capitalists,” then we embrace Marxism without knowing that we accomplish our own downfall.",
]
text = {
    "title": "The Meaning of Capitalism",
    "author": "Russell Kirk",
    "language": "English",
    "written": "May 1, 1963",
    "edition": "“To the Point,” Kirk’s syndicated newspaper column, May 1, 1963; posted by the Russell Kirk Center, November 23, 2015",
    "rights": "© 1963 Russell Kirk. All rights reserved; republished.",
    "rightsShort": "© 1963 Russell Kirk, republished",
    "headnote": "One of Kirk’s short newspaper columns. The two gentlemen he mentions are Louis O. Kelso and Mortimer J. Adler, whose *The Capitalist Manifesto* appeared in 1958.",
    "source": "https://kirkcenter.org/to-the-point/the-meaning-of-capitalism/",
    "sourceName": "The Russell Kirk Center",
    "downloads": True,
    "parts": [{"heading": "The Meaning of Capitalism", "chapters": [{"label": "", "paras": paras}]}],
}
cov = "images/covers/kirk-meaning-of-capitalism.webp"
if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
with open(os.path.join(ROOT, "texts", "kirk-meaning-of-capitalism.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/kirk/build_meaning_of_capitalism.py. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print("ok")
