"""
Map class names (folder names in the dataset) to Arabic text.

ArASL2018 uses Latin folder names like "aleff", "bb", "taa"...
RGB ArASL (Kaggle) uses names like "Alef", "Beh", "Teh_Marbuta"...
If a folder name is not found here we just show the folder name itself,
so for words you can simply name the folders in Arabic (e.g. "مرحبا").
تأكدوا من الجدول مع صور الداتا، وعدلوه لو لقيتوا حرف غلط.
"""

LETTER_NAMES = {
    # ArASL2018 folder names
    "aleff": "ا", "alif": "ا",
    "bb": "ب", "ba": "ب",
    "ta": "ت",
    "thaa": "ث",
    "jeem": "ج",
    "haa": "ح",
    "khaa": "خ",
    "dal": "د",
    "thal": "ذ",
    "ra": "ر",
    "zay": "ز",
    "seen": "س",
    "sheen": "ش",
    "saad": "ص",
    "dhad": "ض",
    "taa": "ط",
    "dha": "ظ",
    "ain": "ع",
    "ghain": "غ",
    "fa": "ف",
    "gaaf": "ق",
    "kaaf": "ك",
    "laam": "ل",
    "meem": "م",
    "nun": "ن",
    "ha": "ه",
    "waw": "و",
    "ya": "ي",
    "yaa": "ى",
    "toot": "ة",
    "al": "ال",
    "la": "لا",
    # RGB ArASL (Kaggle) folder names
    "alef": "ا", "beh": "ب", "teh": "ت", "theh": "ث", "hah": "ح", "khah": "خ",
    "reh": "ر", "zain": "ز", "sad": "ص", "dad": "ض", "tah": "ط", "zah": "ظ",
    "feh": "ف", "qaf": "ق", "kaf": "ك", "lam": "ل", "noon": "ن", "heh": "ه",
    "yeh": "ي", "teh_marbuta": "ة", "laa": "لا",
}


def to_arabic(label: str) -> str:
    """Return the Arabic text for a class name (or the name itself)."""
    return LETTER_NAMES.get(label.strip().lower(), label)
