from collections import Counter
import regex as re

RTL_PUNCT_SCORES = {
    "\u061f": ("Arabic", 12.0),
    "\u060c": ("Arabic", 8.0),
    "\u061b": ("Arabic", 8.0),
}

NATIVE_DIGIT_RANGES = [
    (0x0660, 0x0669, "Arabic", 6.0),
    (0x0E50, 0x0E59, "Thai", 10.0),
    (0x0ED0, 0x0ED9, "Lao", 10.0),
    (0x17E0, 0x17E9, "Khmer", 10.0),
    (0x0966, 0x096F, "Hindi", 6.0),
    (0x0A66, 0x0A6F, "Punjabi", 8.0),
    (0x0C66, 0x0C6F, "Kannada", 8.0),
    (0x0D66, 0x0D6F, "Malayalam", 8.0),
    (0x0BE6, 0x0BEF, "Tamil", 8.0),
    (0x1040, 0x1049, "Burmese", 8.0),
]

SCRIPT_RANGES = [
    (0x0530, 0x058F, [("Armenian", 10.0)]),
    (0x1E900, 0x1E95F, [("Fula (Adlam)", 12.0)]),
    (0x1780, 0x17FF, [("Khmer", 10.0)]),
    (0x1700, 0x171F, [("Tagalog (Baybayin)", 12.0)]),
    (0x0C80, 0x0CFF, [("Kannada", 10.0)]),
    (0x0D00, 0x0D7F, [("Malayalam", 10.0)]),
    (0x0B80, 0x0BFF, [("Tamil", 10.0)]),
    (0x0370, 0x03FF, [("Greek", 10.0)]),
    (0x0900, 0x097F, [("Hindi", 10.0)]),
    (0x0A00, 0x0A7F, [("Punjabi", 10.0)]),
    (0x3040, 0x309F, [("Japanese", 14.0)]),
    (0x30A0, 0x30FF, [("Japanese", 12.0)]),
    (0x10A0, 0x10FF, [("Georgian (Mkhedruli)", 8.0), ("Georgian (Asomtavruli)", 4.0)]),
    (0x2D00, 0x2D2F, [("Georgian (Nuskhuri)", 10.0)]),
    (0xAC00, 0xD7AF, [("Korean", 12.0)]),
    (0x1100, 0x11FF, [("Korean", 10.0)]),
    (0x0E80, 0x0EFF, [("Lao", 10.0)]),
    (0x0E00, 0x0E7F, [("Thai", 10.0)]),
    (0x07C0, 0x07FF, [("Manding (N'Ko)", 12.0)]),
    (0x1200, 0x137F, [("Amharic", 10.0)]),
    (0x0600, 0x06FF, [("Arabic", 6.0), ("Uyghur", 5.0)]),
    (0x0750, 0x077F, [("Arabic", 4.0), ("Uyghur", 5.0)]),
    (0xFB50, 0xFDFF, [("Arabic", 4.0), ("Uyghur", 4.0)]),
    (0xFE70, 0xFEFF, [("Arabic", 4.0), ("Uyghur", 4.0)]),
    (0x0700, 0x074F, [("Aramaic (Syriac)", 12.0)]),
    (0x0590, 0x05FF, [("Hebrew", 10.0)]),
    (0x1000, 0x109F, [("Burmese", 10.0)]),
    (0x4E00, 0x9FFF, [("Chinese", 6.0), ("Japanese", 3.0)]),
    (0x0400, 0x04FF, [
        ("Russian", 4.0), ("Ukrainian", 4.0), ("Belarusian", 4.0),
        ("Bulgarian", 4.0), ("Serbian", 4.0), ("Macedonian", 4.0),
        ("Kazakh", 4.0), ("Kyrgyz", 4.0), ("Mongolian", 4.0),
        ("Buryat", 4.0), ("Tajik", 4.0),
    ]),
]

CHAR_WEIGHTS = {
    "ї": {"Ukrainian": 28.0, "Russian": -15.0, "Belarusian": -15.0},
    "є": {"Ukrainian": 24.0, "Russian": -12.0},
    "ґ": {"Ukrainian": 25.0},
    "і": {"Ukrainian": 10.0, "Belarusian": 8.0, "Russian": -8.0},
    "ў": {"Belarusian": 30.0, "Russian": -15.0, "Ukrainian": -15.0},
    "ё": {"Russian": 8.0, "Belarusian": 6.0},
    "ы": {"Russian": 8.0, "Belarusian": 6.0, "Ukrainian": -6.0},
    "ъ": {"Bulgarian": 8.0, "Russian": 6.0, "Belarusian": -8.0},
    "'": {"Ukrainian": 8.0, "Belarusian": 8.0},
    "ђ": {"Serbian": 30.0},
    "ј": {"Serbian": 16.0, "Macedonian": 16.0},
    "љ": {"Serbian": 16.0, "Macedonian": 16.0},
    "њ": {"Serbian": 16.0, "Macedonian": 16.0},
    "ћ": {"Serbian": 30.0},
    "ѓ": {"Macedonian": 30.0},
    "ќ": {"Macedonian": 30.0},
    "ѕ": {"Macedonian": 28.0},
    "қ": {"Kazakh": 14.0, "Tajik": 10.0},
    "ғ": {"Kazakh": 18.0},
    "ұ": {"Kazakh": 24.0},
    "ә": {"Kazakh": 20.0},
    "ң": {"Kyrgyz": 12.0, "Mongolian": 8.0},
    "ү": {"Kyrgyz": 10.0, "Kazakh": 8.0, "Mongolian": 8.0},
    "ө": {"Mongolian": 10.0, "Kyrgyz": 8.0, "Kazakh": 8.0},
    "ҷ": {"Tajik": 26.0},
    "ӣ": {"Tajik": 24.0},
    "ئ": {"Uyghur": 18.0},
    "ە": {"Uyghur": 22.0},
    "ۆ": {"Uyghur": 22.0},
    "ۈ": {"Uyghur": 24.0},
    "ې": {"Uyghur": 22.0},
    "ة": {"Arabic": 14.0, "Uyghur": -10.0},
    "ى": {"Arabic": 6.0},
}


def _is_ignored_char(ch: str) -> bool:
    if ch.isspace() or ch.isascii():
        return True
    if ch in RTL_PUNCT_SCORES:
        return False
    return bool(re.match(r"^[\p{P}\p{S}]$", ch))


def detect_language(
    text: str,
    min_score: float = 8.0,
    min_margin: float = 2.0,
) -> tuple[str | None, dict[str, float]]:
    scores: Counter[str] = Counter()

    for ch in text:
        if _is_ignored_char(ch):
            continue

        if ch in RTL_PUNCT_SCORES:
            lang, pts = RTL_PUNCT_SCORES[ch]
            scores[lang] += pts
            continue

        cp = ord(ch)
        matched_range = False

        for start, end, entries in SCRIPT_RANGES:
            if start <= cp <= end:
                matched_range = True
                for lang, weight in entries:
                    scores[lang] += weight

        for start, end, lang, weight in NATIVE_DIGIT_RANGES:
            if start <= cp <= end:
                matched_range = True
                scores[lang] += weight

        if ch in CHAR_WEIGHTS:
            for lang, delta in CHAR_WEIGHTS[ch].items():
                scores[lang] += delta
        elif not matched_range:
            continue

    if not scores:
        return None, {}

    ranked = scores.most_common()
    best_lang, best_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0

    if best_score < min_score or (best_score - second_score) < min_margin:
        return None, dict(ranked)

    return best_lang, dict(ranked)