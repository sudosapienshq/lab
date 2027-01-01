"""Learns how people spell Hindi in English letters, and writes spelling.js for romanise.js.

Data:
- The Hindi part of Dakshina (Google, CC BY-SA 4.0): Hindi words and Wikipedia sentences that people typed in English letters.
  https://storage.googleapis.com/gresearch/dakshina/dakshina_dataset_v1.0.tar (2 GB; only hi/lexicons and hi/romanized are needed)
- PHINC (Srivastava and Singh, CC BY 4.0): Hinglish posts from social media, with an English translation. It has no Hindi letters, so it
  only says which of Dakshina's spellings people use in chat: "yeh", not "yah".
  https://huggingface.co/datasets/LingoIITGN/PHINC/resolve/main/PHINC.csv
- Aksharantar (AI4Bharat, CC BY 4.0 and CC0): Hindi letters and English letters for 1.3 million words. We take only the English words, so
  वीकेंड is "weekend", not "wikend".
  https://huggingface.co/datasets/ai4bharat/Aksharantar/resolve/main/hin.zip

Run: python3 train.py <folder>/dakshina_dataset_v1.0/hi <folder>/PHINC.csv <folder with the files from hin.zip>
It prints the score on words, sentences and posts that it did not train on.
"""
import collections
import csv
import json
import math
import pathlib
import re
import sys
import unicodedata

HERE, CHAT, ENGLISH = sys.argv[1:4]
OUT = pathlib.Path(__file__).with_name("spelling.js")
LONGEST = 4  # English letters for one Hindi letter
# How many Hindi letters before and after a letter decide its spelling, from none to many.
VIEWS = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (4, 4), (5, 5)]
WRONG = -4  # a pair less likely than this, for each Hindi letter, is two different words that stood in the same place
TRUST = 3  # how much evidence a wider view needs before it beats a narrower one
FORMAL = 20  # how many chat posts Dakshina's spellings of a word count for

Counts = lambda: collections.defaultdict(collections.Counter)


def letters(word):  # romanise.ts cuts words the same way
    return re.findall("[\u0915-\u0939]\u093c?|.", word)


def read(path):
    with open(f"{HERE}/{path}", encoding="utf8") as lines:
        return [unicodedata.normalize("NFC", line.rstrip("\n")).split("\t") for line in lines]


def lexicon(part):
    words = Counts()
    for hindi, latin, votes in read(f"lexicons/hi.translit.sampled.{part}.tsv"):
        words[hindi][latin.lower()] += int(votes)
    return words


def sentences():
    first_half = {line[0].strip() for line in read("romanized/hi.romanized.rejoined.dev.native.txt")}
    seen, unseen = Counts(), Counts()
    for hindi, latin in read("romanized/hi.romanized.rejoined.tsv"):
        a, b = hindi.split(), latin.split()
        if len(a) != len(b):
            continue
        for x, y in zip(a, b):
            x, y = re.sub("[^\u0900-\u0963\u0970-\u097f]", "", x), re.sub(r"\W", "", y).lower()
            if x and re.fullmatch("[a-z]+", y):
                (seen if hindi.strip() in first_half else unseen)[x][y] += 1
    return seen, unseen


def posts():
    """How often each word comes in the Hinglish posts: one part to learn from, one to test on."""
    words = lambda text: re.findall("[a-z]+", re.sub(r"[@#]\S+|https?\S+", "", text.lower()))
    learn, test = collections.Counter(), collections.Counter()
    with open(CHAT, encoding="utf8", errors="replace") as file:
        for i, (post, translation) in enumerate(list(csv.reader(file))[1:]):
            post, translation = words(post), words(translation)
            if sum(word in translation for word in post) * 2 < len(post):  # the others are English already
                (learn if i % 5 else test).update(post)
    return learn, test


def english_words(*parts):
    """English words in Hindi letters. A word is English if it comes twice or more in the English translations of the posts."""
    with open(CHAT, encoding="utf8", errors="replace") as file:
        english = collections.Counter(word for row in list(csv.reader(file))[1:] for word in re.findall("[a-z]+", row[1].lower()))
    words = Counts()
    for part in parts:
        with open(f"{ENGLISH}/hin_{part}.json", encoding="utf8") as lines:
            for entry in map(json.loads, lines):
                hindi, latin = unicodedata.normalize("NFC", entry["native word"]), entry["english word"].lower()
                if entry["source"] != "Dakshina" and len(latin) > 2 and english[latin] > 1:  # Dakshina is in there too
                    words[hindi][latin] = 1
    return words


def usual(spellings):  # the others are mostly typing mistakes
    return {spelling: count for spelling, count in spellings.items() if count * 50 >= max(spellings.values())}


def as_in_chat(formal, frequency, chat, rounds=30):
    """Counts each spelling as often as chat uses it. "main" can be मैं or में, so each spelling goes to the word that most likely
    made it, and then the chances are worked out again."""
    formal = {word: usual(spellings) for word, spellings in formal.items()}
    share = {word: {s: n / sum(spellings.values()) for s, n in spellings.items()} for word, spellings in formal.items()}
    total = sum(chat.values())
    hindi_words = sum(frequency.values())
    start = {word: (frequency[word] + 0.1) / hindi_words for word in formal}
    common = dict(start)
    makers = collections.defaultdict(list)
    for word, spellings in formal.items():
        for spelling in spellings:
            makers[spelling].append(word)
    for _ in range(rounds):
        found = Counts()
        for spelling, words in makers.items():
            found[max(words, key=lambda word: common[word] * share[word][spelling])][spelling] = chat[spelling]
        for word, spellings in formal.items():
            size, seen_in_chat = sum(spellings.values()), sum(found[word].values())
            trust = min(FORMAL, size)
            share[word] = {s: (trust * n / size + found[word][s]) / (trust + seen_in_chat) for s, n in spellings.items()}
            common[word] = (seen_in_chat / total + start[word]) / 2
    return {w: collections.Counter({s: p * (sum(formal[w].values()) + sum(found[w].values())) for s, p in share[w].items()}) for w in formal}


def examples(words):
    """(letters, spelling, weight) for the most used spellings of each word."""
    for word, spellings in words.items():
        total, most = sum(spellings.values()), max(spellings.values())
        for spelling, count in spellings.items():
            if re.fullmatch("[a-z]+", spelling) and count * 3 >= most and len(spelling) <= LONGEST * len(letters(word)):
                yield letters(word), spelling, count / total * (1 + math.log(total))


def learn_pairs(data, rounds=12):
    """How likely each Hindi letter is to become each piece of English spelling. Nobody marked which piece belongs to which
    letter, so this guesses, counts and guesses again (expectation maximisation)."""
    chance = None
    for _ in range(rounds):
        get = chance.get if chance else (lambda pair, _: 0.2 * 0.1 ** abs(len(pair[1]) - 1))
        counts = collections.Counter()
        for hindi, latin, weight in data:
            n, m = len(hindi), len(latin)
            ahead = [[0.0] * (m + 1) for _ in range(n + 1)]
            behind = [[0.0] * (m + 1) for _ in range(n + 1)]
            ahead[0][0] = behind[n][m] = 1
            steps = [(i, j, j + size, get((hindi[i], latin[j : j + size]), 0)) for i in range(n) for j in range(m + 1) for size in range(min(LONGEST, m - j) + 1)]
            for i, j, end, p in steps:
                ahead[i + 1][end] += ahead[i][j] * p
            for i, j, end, p in reversed(steps):
                behind[i][j] += p * behind[i + 1][end]
            if ahead[n][m]:
                for i, j, end, p in steps:
                    counts[hindi[i], latin[j:end]] += weight * ahead[i][j] * p * behind[i + 1][end] / ahead[n][m]
        totals = collections.Counter()
        for (letter, _), count in counts.items():
            totals[letter] += count
        chance = {pair: count / totals[pair[0]] for pair, count in counts.items() if count > 1e-5 * totals[pair[0]]}
    return chance


def split(hindi, latin, chance):
    """The likeliest way to share the spelling out over the letters."""
    paths = {0: (0, [])}
    for letter in hindi:
        longer = {}
        for at, (score, pieces) in paths.items():
            for size in range(min(LONGEST, len(latin) - at) + 1):
                piece = latin[at : at + size]
                p = chance.get((letter, piece))
                if p and (at + size not in longer or score + math.log(p) > longer[at + size][0]):
                    longer[at + size] = (score + math.log(p), pieces + [piece])
        paths = longer
    score, pieces = paths.get(len(latin), (0, []))
    return pieces if score > WRONG * len(hindi) else []


def views(hindi, i):  # romanise.ts builds the same keys
    padded = ["^"] * 5 + hindi + ["$"] * 5
    i += 5
    return ["".join(padded[i - before : i]) + "|" + padded[i] + "|" + "".join(padded[i + 1 : i + 1 + after]) for before, after in VIEWS]


def train(data):
    chance = learn_pairs(data)
    levels, narrower = [Counts() for _ in VIEWS], {}
    for hindi, latin, weight in data:
        for i, piece in enumerate(split(hindi, latin, chance)):
            keys = views(hindi, i)
            for level, key in zip(levels, keys):
                level[key][piece] += weight
            narrower.update(zip(keys[1:], keys))
    table, likely, choice = {}, {}, {}
    for level in levels:
        for key, counts in level.items():
            wider_than = narrower.get(key)
            total = sum(counts.values()) + (TRUST if wider_than else 0)
            mix = collections.Counter({piece: TRUST * p / total for piece, p in likely.get(wider_than, {}).items()})
            for piece, count in counts.items():
                mix[piece] += count / total
            likely[key], choice[key] = mix, max(mix, key=mix.get)
            if choice[key] != choice.get(wider_than):  # a view that changes nothing is left out
                table[key] = choice[key]
    return table


def spell(word, table):
    hindi = letters(word)
    return "".join(next((table[key] for key in reversed(views(hindi, i)) if key in table), "") for i in range(len(hindi)))


seen, unseen = sentences()
chat, unseen_chat = posts()
formal = lexicon("train")
for word, spellings in seen.items():
    formal[word].update(spellings)
frequency = collections.Counter({word: sum(spellings.values()) for word, spellings in seen.items()})
unseen_english = english_words("valid", "test")
for word, spellings in english_words("train").items():
    if word not in formal and word not in unseen_english:
        formal[word] = spellings
unseen_english = {word: spellings for word, spellings in unseen_english.items() if word not in formal}
table = train(list(examples(as_in_chat(formal, frequency, chat))))
with open(OUT, "w", encoding="utf8") as out:
    out.write(f"export default {json.dumps(table, ensure_ascii=False, separators=(',', ':'))}\n")
print(f"{len(table)} entries in {OUT}")
for name, words in ("new words", lexicon("test")), ("new English words", unseen_english), ("words of new sentences", unseen):
    right = sum(spell(word, table) in spellings for word, spellings in words.items())
    print(f"{name}: {100 * right / len(words):.1f}% of {len(words)} spelled as a person spelled them")
right = total = 0
for word, spellings in unseen.items():
    used = {s: unseen_chat[s] for s in usual(spellings) if unseen_chat[s]}
    if len(used) > 1:  # chat has a favourite
        total += 1
        right += unseen_chat[spell(word, table)] == max(used.values())
print(f"new posts: {100 * right / total:.1f}% of {total} words that people spell in more than one way have the favourite spelling")
