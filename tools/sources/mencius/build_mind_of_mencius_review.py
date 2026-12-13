"""Build texts/nature-mind-of-mencius.js: the unsigned review of Ernst Faber's The Mind of Mencius in Nature,
Dec. 1, 1881 ("Our Book Shelf," pp. 99-100). Public domain. Text checked against the page scan
(tools/sources/mencius/nature-1881-12-01.pdf); the scan's OCR slips are corrected."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
paras = [
    "Mr. Faber is already well known in the field of Chinese studies by his digest of the doctrines of Confucius. In the present volume he gives us a systematic digest of those of Mencius, the greatest and most popular of the disciples of Confucius. These two philosophers form the bulwarks of Chinese conservatism, against the doctrines of socialism and communism, which first thrust themselves into notice after the death of Confucius. These men, as the translator remarks, made no appeal to external credentials; they rather based the truth of their mission on the conformity of their doctrines with the essentials of the human mind, as shown by observation. To them the “state” is everything—it is “the sum of all human endeavours, natural and civilised, working together as a united organisation.” For about 3000 years the political fabric of China, based on the principles of which Confucius and his disciples were the exponents rather than originators, has held together in spite of shocks before which any other system known in history would have disappeared, and at the present day seems as vital and vigorous as at any portion of its existence. To explain by the light of the best commentators what these principles, as enunciated by Mencius were, is the object of Mr. Faber. This philosopher was a contemporary of Plato and Aristotle, but his doctrines are still living and active principles in Chinese ethics and politics. The value of this work will be perceived when it is remembered that at no time since relations commenced between China and the West has the former been so powerful—we had almost said aggressive—as now. She is drawing closer to us as time goes on, but there is no evidence that the tenacity of her hold on her ancient political doctrines is relaxing. For those who will give it careful study Mr. Faber’s work is one of the most valuable of the excellent series to which it belongs.",
]
text = {
    "title": "The Mind of Mencius",
    "subtitle": "A review",
    "author": "Nature (unsigned review)",
    "language": "English",
    "written": "December 1, 1881",
    "edition": "*Nature*, vol. 25, no. 631 (December 1, 1881), “Our Book Shelf,” pp. 99–100",
    "rights": "",
    "headnote": "A short notice of *The Mind of Mencius* by the German missionary Ernst Faber, translated by A. B. Hutchinson for Trübner’s Oriental Series (1881). The reviewer reads Confucius and Mencius as the bulwarks of Chinese conservatism.",
    "source": "https://www.nature.com/articles/025099b0",
    "sourceName": "Nature",
    "downloads": True,
    "parts": [{"heading": "The Mind of Mencius", "chapters": [{"label": "", "paras": paras}]}],
}
cov = "images/covers/nature-mind-of-mencius.webp"
if os.path.exists(os.path.join(ROOT, cov)): text["cover"] = cov
with open(os.path.join(ROOT, "texts", "nature-mind-of-mencius.js"), "w", encoding="utf-8") as f:
    f.write("/* Built by tools/sources/mencius/build_mind_of_mencius_review.py. Public domain. */\nwindow.TEXT = " + json.dumps(text, ensure_ascii=False) + ";\n")
print("ok")
