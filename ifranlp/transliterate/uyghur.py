def transliterate_uyghur(text):
    mapping = {
        "غ": "gh",
        "ش": "sh",
        "چ": "ch",
        "ژ": "zh",
        "ڭ": "ng",

        "ې": "ë",
        "ۆ": "ö",
        "ۈ": "ü",

        "ب": "b", "پ": "p", "ت": "t", "ج": "j",
        "خ": "x", "د": "d", "ر": "r", "ز": "z",
        "س": "s", "ف": "f", "ق": "q", "ك": "k",
        "گ": "g", "ل": "l", "م": "m", "ن": "n",
        "ھ": "h", "ي": "y", "و": "w",

        "ا": "a",
        "ە": "e",
        "و": "o",
        "ئ": "\'",
        "ۇ": "u",
        "ى": "i",
        "ۋ": 'w',


        "ع": "’",
        "ث": "s",
        "ذ": "z",
        "ص": "s",
        "ض": "z",
        "ط": "t",
        "ظ": "z",

        "،": ",",
        "؟": "?",
    }

    transliterated_text = text
    for uey, uly in mapping.items():
        transliterated_text = transliterated_text.replace(uey, uly)

    return transliterated_text