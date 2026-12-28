"""Local probe of Google's Nepali pronunciation dictionary. No model changes."""

import hashlib
import json
import unicodedata
import urllib.request
from collections import defaultdict
from pathlib import Path

REV = "a90601024f07ab7e96c911243324e0adeb16da96"
SHA = "a9f616db4ecc35ecde4e519e1438c5501d8574b3623d43370fb0089a31ea8a83"


def norm(s):
    return unicodedata.normalize("NFC", s.replace("\u200d", "").replace("\u200c", ""))


def load():
    p = Path("build/g2p/lexicon.tsv")
    if not p.exists():
        p.parent.mkdir(exist_ok=True, parents=True)
        url = f"https://raw.githubusercontent.com/google/language-resources/{REV}/ne/data/lexicon.tsv"
        with urllib.request.urlopen(url, timeout=30) as r:
            raw = r.read()
        if hashlib.sha256(raw).hexdigest() != SHA:
            raise ValueError("Dictionary checksum failed")
        p.write_bytes(raw)
    raw = p.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("Dictionary checksum failed")
    lex = defaultdict(set)
    for line in raw.decode().splitlines():
        if not line or line.startswith("#"):
            continue
        word, phones, *_ = line.split("\t")
        if phones.strip():
            lex[norm(word)].add(phones)
    return dict(lex)


def coverage(lex, texts):
    words = [norm(w.strip("।॥.,!?“”()")) for t in texts for w in t.split()]
    types = set(words)
    print(
        len(texts),
        "sentences",
        sum(w in lex for w in words),
        "/",
        len(words),
        "tokens",
        len(types & lex.keys()),
        "/",
        len(types),
        "types",
        sum(len(lex.get(w, ())) > 1 for w in types),
        "ambiguous types",
    )


if __name__ == "__main__":
    from connected_yau import suffix
    from expand_eval import hold, rows
    from ref16 import lines

    lex = load()
    print(len(lex), "distinct spellings")
    coverage(lex, [r["text"] for r in rows if r["speaker_id"] not in hold])
    coverage(lex, [t for _, _, t in lines])
    for w in lines[9][-1].split():
        print(w, sorted(lex.get(w, ())))
    print(
        "missing",
        sorted({w for _, _, t in lines for w in t.split() if norm(w) not in lex}),
    )
    finals = [v for w, vs in lex.items() if suffix.search(w) for v in vs]
    print(
        len(finals),
        "ending pronunciations",
        sum(v.endswith("y axwn") for v in finals),
        "y axwn",
    )
    coverage(
        lex,
        [
            json.loads(l)["text"]
            for l in Path("build/corpus54/train.jsonl").read_text().splitlines()
        ],
    )
