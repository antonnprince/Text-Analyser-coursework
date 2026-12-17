# import re
# from collections import Counter

# import nltk
# from nltk.tokenize import sent_tokenize

# # Tokenizer B: letters, with apostrophes allowed inside a word (don't, it's)
# WORD_PATTERN = re.compile(r"[a-z]+(?:'[a-z]+)*")

# EXCLUDED_WORDS = {
#     "i", "me", "my", "myself", "we", "our", "ours",
#     "ourselves", "you", "your", "yours", "yourself",
#     "yourselves", "he", "him", "his", "himself",
#     "she", "her", "hers", "herself", "it", "its",
#     "itself", "they", "them", "their", "theirs",
#     "themselves", "what", "which", "who", "whom",
#     "this", "that", "these", "those", "am", "is",
#     "are", "was", "were", "be", "been", "being",
#     "have", "has", "had", "having", "do", "does",
#     "did", "doing", "a", "an", "the", "and", "but",
#     "if", "or", "because", "as", "until", "while",
#     "of", "at", "by", "for", "with", "about",
#     "against", "between", "into", "through", "during",
#     "before", "after", "above", "below", "to", "from",
#     "up", "down", "in", "out", "on", "off", "over",
#     "under", "again", "further", "then", "once",
#     "here", "there", "when", "where", "why", "how",
#     "all", "any", "both", "each", "few", "more",
#     "most", "other", "some", "such", "no", "nor",
#     "not", "only", "own", "same", "so", "than",
#     "too", "very", "s", "t", "can", "will", "just",
#     "don", "should", "now"
# }

# def sentence_start_words(filename, n=30):
#     """Return the n most frequent sentence-starting words as (word, count) pairs."""
#     with open(filename, encoding="utf-8") as f:
#         text = f.read().replace("’", "'")  # normalise curly apostrophes

#     # Split into sentences with NLTK's Punkt model (downloaded once if missing)
#     try:
#         sentences = sent_tokenize(text)
#     except LookupError:
#         nltk.download("punkt_tab", quiet=True)
#         sentences = sent_tokenize(text)

#     # Take the first word of each sentence, skipping leading quotes, dashes, etc.
#     starts = []
#     for sentence in sentences:
#         match = WORD_PATTERN.search(sentence.lower())
#         if match:
#             word = match.group()

#             if word not in EXCLUDED_WORDS:
#                 starts.append(word)

#     return Counter(starts).most_common(n)


# if __name__ == "__main__":
#     print(sentence_start_words("sample.txt"))


import re
import nltk
from collections import Counter
from nltk.tokenize import sent_tokenize

WORD_PATTERN = re.compile(r"[a-z]+(?:'[a-z]+)*")

EXCLUDED_WORDS = set("""
i me my myself we our ours ourselves you your yours yourself
yourselves he him his himself she her hers herself it its itself
they them their theirs themselves what which who whom this that
these those am is are was were be been being have has had having
do does did doing a an the and but if or because as until while
of at by for with about against between into through during before
after above below to from up down in out on off over under again
further then once here there when where why how all any both each
few more most other some such no nor not only own same so than
too very s t can will just don should now
""".split())



ABBREVIATIONS = [
    "Mr.", "Mrs.", "Ms.", "Miss.", "Dr.", "Prof.", "Rev.",
    "Hon.", "Sr.", "Jr.", "Esq.", "Capt.", "Cap.", "Col.",
    "Gen.", "Lt.", "Lieut.", "Sgt.", "Maj.", "Adm.",
    "Cmdr.", "Fr.", "Br.", "St.", "Messrs.", "Mmes.",

    "etc.", "e.g.", "i.e.", "vs.", "viz.", "cf.", "et al.",
    "approx.", "dept.", "misc.", "no.", "nos.", "fig.",
    "figs.", "vol.", "vols.", "pp.", "p.", "ch.", "chs.",
    "ed.", "eds.", "rev.", "trans.", "repr.", "ibid.",
    "op. cit.", "loc. cit.", "inc.", "est.", "assn.",
    "co.", "corp.", "ltd.", "plc.", "bros.", "div.",
    "ext.", "ref.", "refs.", "resp.", "temp.", "max.",
    "min.", "avg.", "subj.", "obj.",

    "Ph.D.", "PhD.", "M.D.", "D.Phil.", "D.Sc.",
    "M.Sc.", "M.S.", "B.Sc.", "B.S.", "B.A.",
    "M.A.", "B.Tech.", "M.Tech.", "B.E.", "M.E.",
    "B.Com.", "M.Com.", "B.Ed.", "M.Ed.",
    "MBA.", "M.B.A.", "LL.B.", "LL.M.",
    "B.Arch.", "M.Arch.",

    "U.S.", "U.S.A.", "U.K.", "U.A.E.", "U.N.",
    "E.U.", "U.S.S.R.", "D.C.", "N.Y.", "L.A.",
    "N.J.", "P.R.C.", "G.B.", "N.I.", "R.O.C.",

    "a.m.", "p.m.", "A.M.", "P.M.",
    "Jan.", "Feb.", "Mar.", "Apr.", "Jun.",
    "Jul.", "Aug.", "Sep.", "Sept.", "Oct.",
    "Nov.", "Dec.", "Mon.", "Tue.", "Tues.",
    "Wed.", "Thu.", "Thur.", "Thurs.", "Fri.",
    "Sat.", "Sun.",

    "sec.", "min.", "hr.", "hrs.", "ft.", "in.",
    "yd.", "mi.", "lb.", "lbs.", "oz.", "gal.",
    "pt.", "qt.", "cm.", "mm.", "km.", "sq.",
    "cu.", "wt.", "freq.", "eq.",

    "Inc.", "Ltd.", "LLC.", "Corp.", "Co.",
    "PLC.", "LLP.", "Pty.", "AG.", "GmbH.",
    "Acct.", "A/C.", "Inv.", "Amt.", "Bal.",
    "Dr.", "Cr.", "Attn.", "Re.", "Encl.",
    "Enc.", "CC.", "BCC.", "P.O.", "Reg.",
    "Sec.", "Art.", "Cl.", "Para.", "Subsec.",

    "Ave.", "Blvd.", "Rd.", "Ln.", "Ct.",
    "Pl.", "Apt.", "Ste.", "Bldg.", "Mt.", "Ft."
]

# Remove duplicates while preserving order
ABBREVIATIONS = list(dict.fromkeys(ABBREVIATIONS))

# addeed so that nltk does not split sentence at those abbreviations


def sentence_start_words(filename, n=30):

    with open(filename, encoding="utf-8") as f:
        text = f.read().replace("’", "'")

    # Protect abbreviations before preprocessing
    protected = {}

    for i, abbreviation in enumerate(ABBREVIATIONS):
        placeholder = f"ABBREVIATIONPLACEHOLDER{i}X"
        pattern = re.compile(re.escape(abbreviation), re.IGNORECASE)

        text = pattern.sub(placeholder, text)
        protected[placeholder] = abbreviation

    # Insert missing spaces after sentence-ending punctuation
    # Avoid decimal numbers
    text = re.sub(
        r'([.!?])(?=[A-Za-z"\'])',
        r'\1 ',
        text
    )

    # Restore abbreviations
    for placeholder, abbreviation in protected.items():
        text = text.replace(placeholder, abbreviation)

    try:
        nltk.data.find("tokenizers/punkt_tab")
    except LookupError:
        nltk.download("punkt_tab", quiet=True)

    sentences = sent_tokenize(text)

    starts = []

    for sentence in sentences:
        match = WORD_PATTERN.search(sentence.lower())

        if match:
            word = match.group()

            if word not in EXCLUDED_WORDS:
                starts.append(word)

    return Counter(starts).most_common(n)


if __name__ == "__main__":
    print(sentence_start_words("sample.txt"))
