"""Local correction for a dictionary onset error, confined to this experiment."""

from phone_ne import basic, wire


def encode(text):
    return " ".join(
        wire["s"] + basic(w)[1:] if w == "सोध्यो" else basic(w) for w in text.split()
    )


def single(text):
    from phone_ne import phones

    result = []
    for w in text.split():
        x = basic(w)
        if w in ("सोध्यौँ", "बढ्यौँ", "सुन्यौँ", "घुम्यौँ"):
            p = phones(w)
            assert p[-4] == p[-3].removesuffix("h")
            index = len(x) - 4 - (2 if p[-3].endswith("h") else 1)
            assert x[index] == x[index + 1] == wire[p[-4]]
            x = x[:index] + x[index + 1 :]
        result.append(x)
    return " ".join(result)
