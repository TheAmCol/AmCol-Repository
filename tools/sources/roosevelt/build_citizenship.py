"""Build texts/citizenship-in-a-republic.js: Theodore Roosevelt's address at the Sorbonne, Paris, April 23, 1910
("Citizenship in a Republic", with the "man in the arena" passage), public domain.

Source: Roosevelt's own collection, African and European Addresses (New York: Putnam, 1910), Project Gutenberg
EBook #13930 (GITenberg copy, converted from Latin-1), african-and-european-addresses-pg13930.txt. The address
runs from its title to the row of asterisks before "International Peace". Paragraphs are separated by blank lines;
Gutenberg's _underscores_ mark the book's italics and are kept.
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
src = open(os.path.join(HERE, "african-and-european-addresses-pg13930.txt"), encoding="utf-8").read()
start = src.index("\nCITIZENSHIP IN A REPUBLIC\n\nAn Address Delivered at the Sorbonne")
body = src[start:src.index("\nINTERNATIONAL PEACE\n", start)]
body = body.split("April 23, 1910", 1)[1]
body = body[:body.rindex("*       *")].rstrip(" *\n")
paras = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", body) if p.strip()]

text = {
    "title": "Citizenship in a Republic",
    "subtitle": "the “man in the arena” speech",
    "author": "Theodore Roosevelt",
    "language": "English",
    "written": "delivered at the Sorbonne, Paris, April 23, 1910",
    "edition": "Text from Roosevelt's *African and European Addresses* (New York: G. P. Putnam's Sons, 1910)",
    "headnote": "Given in the amphitheatre of the Sorbonne on Roosevelt's journey home from Africa through Europe, a year after he left the presidency. The passage on “the man who is actually in the arena” comes about a fifth of the way through.",
    "source": "https://www.gutenberg.org/ebooks/13930",
    "sourceName": "Project Gutenberg",
    "cover": "images/covers/citizenship-in-a-republic.webp",
    "downloads": True,
    "parts": [{"heading": "Citizenship in a Republic", "chapters": [{"label": "", "paras": paras}]}],
}
with open(os.path.join(ROOT, "texts", "citizenship-in-a-republic.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/roosevelt/build_citizenship.py from Project Gutenberg EBook #13930. Public-domain text. */\n")
    f.write("window.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print(len(paras), "paragraphs,", sum(len(p.split()) for p in paras), "words")
print(paras[0][:120]); print(paras[-1][-120:])
print([p[:90] for p in paras if "arena" in p])
