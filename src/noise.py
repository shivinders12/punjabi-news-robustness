"""Noise perturbation generators for Gurmukhi Punjabi text."""

import random
import re

# Independent vowels
INDEP_VOWELS = {
    "\u0A05": "a",    # ਅ
    "\u0A06": "aa",   # ਆ
    "\u0A07": "i",    # ਇ
    "\u0A08": "ee",   # ਈ
    "\u0A09": "u",    # ਉ
    "\u0A0A": "oo",   # ਊ
    "\u0A0F": "e",    # ਏ
    "\u0A10": "ai",   # ਐ
    "\u0A13": "o",    # ਓ
    "\u0A14": "au",   # ਔ
    "\u0A72": "",     # ੲ (iri base)
    "\u0A73": "",     # ੳ (ura base)
}

# Vowel signs (matras)
MATRAS = {
    "\u0A3E": "a",    # ਾ
    "\u0A3F": "i",    # ਿ
    "\u0A40": "ee",   # ੀ
    "\u0A41": "u",    # ੁ
    "\u0A42": "oo",   # ੂ
    "\u0A47": "e",    # ੇ
    "\u0A48": "ai",   # ੈ
    "\u0A4B": "o",    # ੋ
    "\u0A4C": "au",   # ੌ
}

# Consonants (including nukta forms)
CONSONANTS = {
    "\u0A15": "k",    # ਕ
    "\u0A16": "kh",   # ਖ
    "\u0A17": "g",    # ਗ
    "\u0A18": "gh",   # ਘ
    "\u0A19": "ng",   # ਙ
    "\u0A1A": "ch",   # ਚ
    "\u0A1B": "chh",  # ਛ
    "\u0A1C": "j",    # ਜ
    "\u0A1D": "jh",   # ਝ
    "\u0A1E": "nj",   # ਞ
    "\u0A1F": "t",    # ਟ
    "\u0A20": "th",   # ਠ
    "\u0A21": "d",    # ਡ
    "\u0A22": "dh",   # ਢ
    "\u0A23": "n",    # ਣ
    "\u0A24": "t",    # ਤ
    "\u0A25": "th",   # ਥ
    "\u0A26": "d",    # ਦ
    "\u0A27": "dh",   # ਧ
    "\u0A28": "n",    # ਨ
    "\u0A2A": "p",    # ਪ
    "\u0A2B": "ph",   # ਫ
    "\u0A2C": "b",    # ਬ
    "\u0A2D": "bh",   # ਭ
    "\u0A2E": "m",    # ਮ
    "\u0A2F": "y",    # ਯ
    "\u0A30": "r",    # ਰ
    "\u0A32": "l",    # ਲ
    "\u0A33": "l",    # ਲ਼
    "\u0A35": "v",    # ਵ
    "\u0A36": "sh",   # ਸ਼
    "\u0A38": "s",    # ਸ
    "\u0A39": "h",    # ਹ
    "\u0A59": "kh",   # ਖ਼
    "\u0A5A": "gh",   # ਗ਼
    "\u0A5B": "z",    # ਜ਼
    "\u0A5C": "r",    # ੜ
    "\u0A5E": "f",    # ਫ਼
}

NASALS = {"\u0A02", "\u0A70"}  # bindi, tippi
ADDAK = "\u0A71"
HALANT = "\u0A4D"
NUKTA = "\u0A3C"

# ~105 common Punjabi news/function/topic words -> English equivalents
ENGLISH_MIX_DICT = {
    "ਪੰਜਾਬ": "Punjab",
    "ਭਾਰਤ": "India",
    "ਸਰਕਾਰ": "government",
    "ਪੁਲਿਸ": "police",
    "ਸਕੂਲ": "school",
    "ਕਾਲਜ": "college",
    "ਯੂਨੀਵਰਸਿਟੀ": "university",
    "ਵਿਦਿਆਰਥੀ": "students",
    "ਵਿਦਿਆਰਥੀਆਂ": "students",
    "ਅਧਿਆਪਕ": "teacher",
    "ਅਧਿਆਪਕਾਂ": "teachers",
    "ਪ੍ਰੀਖਿਆ": "exam",
    "ਪ੍ਰੀਖਿਆਵਾਂ": "exams",
    "ਨਤੀਜੇ": "results",
    "ਸਿੱਖਿਆ": "education",
    "ਸਿਹਤ": "health",
    "ਹਸਪਤਾਲ": "hospital",
    "ਡਾਕਟਰ": "doctor",
    "ਡਾਕਟਰਾਂ": "doctors",
    "ਮਰੀਜ਼": "patient",
    "ਮਰੀਜ਼ਾਂ": "patients",
    "ਬਿਮਾਰੀ": "disease",
    "ਇਲਾਜ": "treatment",
    "ਦਵਾਈ": "medicine",
    "ਖੇਡ": "sports",
    "ਖੇਡਾਂ": "sports",
    "ਖਿਡਾਰੀ": "player",
    "ਖਿਡਾਰੀਆਂ": "players",
    "ਮੈਚ": "match",
    "ਟੀਮ": "team",
    "ਜਿੱਤ": "win",
    "ਹਾਰ": "loss",
    "ਟੂਰਨਾਮੈਂਟ": "tournament",
    "ਕ੍ਰਿਕਟ": "cricket",
    "ਹਾਕੀ": "hockey",
    "ਫੁੱਟਬਾਲ": "football",
    "ਵਿਸ਼ਵ": "world",
    "ਦੇਸ਼": "country",
    "ਅਮਰੀਕਾ": "America",
    "ਪਾਕਿਸਤਾਨ": "Pakistan",
    "ਚੀਨ": "China",
    "ਰੂਸ": "Russia",
    "ਯੂਕਰੇਨ": "Ukraine",
    "ਇਜ਼ਰਾਈਲ": "Israel",
    "ਅਪਰਾਧ": "crime",
    "ਕਤਲ": "murder",
    "ਚੋਰੀ": "theft",
    "ਗ੍ਰਿਫਤਾਰ": "arrested",
    "ਗ੍ਰਿਫ਼ਤਾਰ": "arrested",
    "ਮੁਲਜ਼ਮ": "accused",
    "ਅਦਾਲਤ": "court",
    "ਜੇਲ੍ਹ": "jail",
    "ਨਸ਼ਾ": "drugs",
    "ਨਸ਼ਿਆਂ": "drugs",
    "ਮਾਮਲਾ": "case",
    "ਮਾਮਲੇ": "cases",
    "ਜਾਂਚ": "investigation",
    "ਮੌਤ": "death",
    "ਜ਼ਖਮੀ": "injured",
    "ਹਾਦਸਾ": "accident",
    "ਸੜਕ": "road",
    "ਸ਼ਹਿਰ": "city",
    "ਪਿੰਡ": "village",
    "ਜ਼ਿਲ੍ਹਾ": "district",
    "ਰਾਜ": "state",
    "ਮੁੱਖ": "chief",
    "ਮੰਤਰੀ": "minister",
    "ਪ੍ਰਧਾਨ": "prime",
    "ਲੋਕ": "people",
    "ਲੋਕਾਂ": "people",
    "ਬੱਚੇ": "children",
    "ਬੱਚਿਆਂ": "children",
    "ਮਹਿਲਾ": "woman",
    "ਔਰਤ": "woman",
    "ਪਰਿਵਾਰ": "family",
    "ਕਿਸਾਨ": "farmer",
    "ਕਿਸਾਨਾਂ": "farmers",
    "ਰੁਪਏ": "rupees",
    "ਲੱਖ": "lakh",
    "ਕਰੋੜ": "crore",
    "ਸਾਲ": "year",
    "ਮਹੀਨੇ": "months",
    "ਦਿਨ": "day",
    "ਅੱਜ": "today",
    "ਕੱਲ੍ਹ": "yesterday",
    "ਵੱਡਾ": "big",
    "ਵੱਡੀ": "big",
    "ਨਵਾਂ": "new",
    "ਨਵੀਂ": "new",
    "ਨਵੇਂ": "new",
    "ਪਹਿਲਾਂ": "first",
    "ਬਾਅਦ": "after",
    "ਵਿੱਚ": "in",
    "ਨਾਲ": "with",
    "ਅਤੇ": "and",
    "ਤੋਂ": "from",
    "ਲਈ": "for",
    "ਕਰਨ": "do",
    "ਕੀਤਾ": "done",
    "ਕੀਤੀ": "done",
    "ਹੋਇਆ": "happened",
    "ਹੋਈ": "happened",
    "ਗਿਆ": "went",
    "ਦਿੱਤਾ": "gave",
    "ਲਿਆ": "took",
    "ਕਿਹਾ": "said",
    "ਜਾਣਕਾਰੀ": "information",
    "ਰਿਪੋਰਟ": "report",
    "ਖਬਰ": "news",
    "ਖ਼ਬਰ": "news",
}


def romanize_gurmukhi(text: str) -> str:
    """Transliterate Gurmukhi characters to Latin script using a rule table."""
    # Pre-handle nukta combinations if decomposed
    text = text.replace("\u0A16\u0A3C", "\u0A59")
    text = text.replace("\u0A17\u0A3C", "\u0A5A")
    text = text.replace("\u0A1C\u0A3C", "\u0A5B")
    text = text.replace("\u0A2B\u0A3C", "\u0A5E")
    text = text.replace("\u0A38\u0A3C", "\u0A36")
    text = text.replace("\u0A32\u0A3C", "\u0A33")

    out = []
    i = 0
    n = len(text)
    double_next = False

    while i < n:
        ch = text[i]
        if ch == ADDAK:
            double_next = True
            i += 1
            continue
        if ch in CONSONANTS:
            rom = CONSONANTS[ch]
            if double_next:
                rom = rom[0] + rom
                double_next = False
            out.append(rom)
            # Check next char: if not matra/halant/vowel-modifier, add inherent 'a'
            nxt = text[i + 1] if i + 1 < n else ""
            if nxt == HALANT:
                i += 2
                continue
            if nxt not in MATRAS and nxt not in (ADDAK,) and nxt in CONSONANTS:
                out.append("a")
        elif ch in INDEP_VOWELS:
            double_next = False
            out.append(INDEP_VOWELS[ch])
        elif ch in MATRAS:
            out.append(MATRAS[ch])
        elif ch in NASALS:
            out.append("n")
        elif ch in (HALANT, NUKTA):
            pass
        else:
            double_next = False
            out.append(ch)
        i += 1

    res = "".join(out)
    res = re.sub(r"\s+", " ", res).strip()
    return res


def _corrupt_word(word: str, rng: random.Random) -> str:
    if len(word) < 3:
        return word
    op = rng.choice(["delete", "swap", "double"])
    idx = rng.randrange(len(word))
    if op == "delete":
        return word[:idx] + word[idx + 1 :]
    if op == "swap":
        if idx == len(word) - 1:
            idx -= 1
        return word[:idx] + word[idx + 1] + word[idx] + word[idx + 2 :]
    # double
    return word[:idx] + word[idx] + word[idx:]


def add_typos(text: str, rate: float, rng: random.Random) -> str:
    """Apply delete/swap/double typos to `rate` fraction of words."""
    words = text.split()
    out = [
        _corrupt_word(w, rng) if rng.random() < rate else w
        for w in words
    ]
    return " ".join(out)


def mix_english(text: str) -> str:
    """Replace common Punjabi words with English equivalents."""
    words = text.split()
    return " ".join(ENGLISH_MIX_DICT.get(w, w) for w in words)


def apply_condition(text: str, condition: str, seed: int = 42) -> str:
    """Apply a named noise condition to a single headline."""
    rng = random.Random(seed)
    if condition == "clean":
        return text
    if condition == "romanized":
        return romanize_gurmukhi(text)
    if condition == "typo_5":
        return add_typos(text, 0.05, rng)
    if condition == "typo_10":
        return add_typos(text, 0.10, rng)
    if condition == "typo_20":
        return add_typos(text, 0.20, rng)
    if condition == "english_mix":
        return mix_english(text)
    if condition == "combined":
        return add_typos(romanize_gurmukhi(text), 0.10, rng)
    raise ValueError(f"Unknown condition: {condition}")
