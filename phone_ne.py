"""Word-preserving experimental G2P. Private wire symbols map to one GGUF piece each."""

from functools import lru_cache

from ne_dictionary import load, norm

# Proxies only initialize embeddings. Keep the two branches' inventories identical.
proxy = dict(
    zip(
        [
            "k",
            "kh",
            "g",
            "gh",
            "ng",
            "ts",
            "tsh",
            "jh",
            "jhh",
            "tt",
            "tth",
            "dd",
            "ddh",
            "nn",
            "t",
            "th",
            "d",
            "dh",
            "n",
            "p",
            "ph",
            "b",
            "bh",
            "m",
            "y",
            "r",
            "l",
            "w",
            "s",
            "h",
        ],
        [
            "क",
            "ख",
            "ग",
            "घ",
            "ङ",
            "च",
            "छ",
            "ज",
            "झ",
            "ट",
            "ठ",
            "ड",
            "ढ",
            "ण",
            "त",
            "थ",
            "द",
            "ध",
            "न",
            "प",
            "फ",
            "ब",
            "भ",
            "म",
            "य",
            "र",
            "ल",
            "व",
            "स",
            "ह",
        ],
        strict=True,
    )
)
proxy.update(
    ax="अ",
    aa="आ",
    i="इ",
    u="उ",
    e="ए",
    o="ओ",
    axj="अइ",
    aaj="आइ",
    axw="अउ",
    aaw="आउ",
    oj="ओइ",
    ew="एउ",
    ow="ओउ",
)
nasals = ["aawn", "aan", "axwn", "in", "axn", "un", "en", "aajn", "axjn", "own", "ojn"]
aspirates = ["kh", "gh", "tsh", "jhh", "tth", "ddh", "th", "dh", "ph", "bh"]
for p in nasals:
    proxy[p] = proxy[p[:-1]] + "ँ"
# Transport only, never phonetic transliteration. Use non-casing alphabetic code points.
wire = {p: chr(0x1200 + i) for i, p in enumerate(sorted(proxy))}
lexicon = lru_cache(maxsize=1)(load)
cons = dict(
    zip(
        "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसह",
        [
            "k",
            "kh",
            "g",
            "gh",
            "ng",
            "ts",
            "tsh",
            "jh",
            "jhh",
            "n",
            "tt",
            "tth",
            "dd",
            "ddh",
            "nn",
            "t",
            "th",
            "d",
            "dh",
            "n",
            "p",
            "ph",
            "b",
            "bh",
            "m",
            "y",
            "r",
            "l",
            "w",
            "s",
            "s",
            "s",
            "h",
        ],
        strict=True,
    )
)
vowels = dict(
    zip(
        "अआइईउऊएऐओऔािीुूेैोौ",
        [
            "ax",
            "aa",
            "i",
            "i",
            "u",
            "u",
            "e",
            "axj",
            "o",
            "axw",
            "aa",
            "i",
            "i",
            "u",
            "u",
            "e",
            "axj",
            "o",
            "axw",
        ],
        strict=True,
    )
)


def fallback(w):
    result = []
    for i, c in enumerate(w):
        following = w[i + 1 : i + 2]
        if c in cons:
            result.append(cons[c])
            if following and following not in "्ािीुूृेैोौ":
                result.append("ax")
        elif c in vowels:
            result.append(vowels[c])
        elif c == "ृ":
            result.extend(["r", "i"])
        elif c == "ँ" and result and result[-1] + "n" in nasals:
            result[-1] += "n"
        elif c in "ंँ":
            result.append("n")
        elif c == "ः":
            result.append("h")
        elif c != "्":
            return []
    return result


@lru_cache(maxsize=50000)
def phones(word):
    w = norm(word)
    options = lexicon().get(w)
    if options:
        return tuple(p for p in min(options).split() if p != ".")
    for ending in ("मा", "ले", "को", "लाई"):
        if (
            w.endswith(ending)
            and w[: -len(ending)] in lexicon()
            and ending in lexicon()
        ):
            return phones(w[: -len(ending)]) + phones(ending)
    return tuple(fallback(w))


def encode(t, dedicated):
    encoded = []
    for w in t.split():
        seq = []
        for p in phones(w):
            if not dedicated and p in nasals:
                seq.extend([p[:-1], "n"])
            elif not dedicated and p in aspirates:
                seq.extend([p[:-1], "h"])
            else:
                seq.append(p)
        encoded.append("".join(wire[p] for p in seq) or w)
    return " ".join(encoded)


def basic(t):
    return encode(t, False)


def full(t):
    return encode(t, True)
