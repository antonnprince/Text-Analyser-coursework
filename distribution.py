
import re
import nltk
import statistics
from nltk.tokenize import sent_tokenize

# Tokenizer: letters with apostrophes allowed inside words
WORD_PATTERN = re.compile(r"[a-z]+(?:'[a-z]+)*")

# Words excluded from analysis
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

# Common abbreviations
ABBREVIATIONS = [
    "Mr.", "Mrs.", "Ms.", "Miss.", "Dr.", "Prof.", "Rev.",
    "Hon.", "Sr.", "Jr.", "Esq.", "Capt.", "Col.", "Gen.",
    "Lt.", "Sgt.", "Maj.", "etc.", "e.g.", "i.e.", "vs.",
    "approx.", "dept.", "misc.", "no.", "fig.", "vol.",
    "pp.", "p.", "ch.", "ed.", "eds.", "inc.", "est.",
    "co.", "corp.", "ltd.", "plc.", "Ph.D.", "M.D.",
    "M.Sc.", "B.Sc.", "B.Tech.", "M.Tech.",
    "U.S.", "U.K.", "U.S.A.", "U.N.", "E.U.",
    "a.m.", "p.m.", "Jan.", "Feb.", "Mar.", "Apr.",
    "Jun.", "Jul.", "Aug.", "Sep.", "Sept.", "Oct.",
    "Nov.", "Dec.", "Mon.", "Tue.", "Wed.", "Thu.",
    "Fri.", "Sat.", "Sun.", "Ave.", "Blvd.", "Rd.",
    "Ln.", "St.", "Mt.", "Ft."
]


def sentence_length_distribution(filename):
    """Calculate sentence count, mean, median and standard deviation."""

    with open(filename, encoding="utf-8") as f:
        text = f.read().replace("’", "'")

    # Protect abbreviations before sentence tokenization
    protected = {}

    for i, abbreviation in enumerate(ABBREVIATIONS):
        placeholder = f"ABBRPLACEHOLDER{i}X"

        text = re.sub(
            re.escape(abbreviation),
            placeholder,
            text,
            flags=re.IGNORECASE
        )

        protected[placeholder] = abbreviation

    # Add missing spaces after sentence-ending punctuation
    text = re.sub(
        r'([.!?])(?=[A-Za-z"\'])',
        r'\1 ',
        text
    )

    # Download NLTK tokenizer if missing
    try:
        nltk.data.find("tokenizers/punkt_tab")
    except LookupError:
        nltk.download("punkt_tab", quiet=True)

    # Split text into sentences
    sentences = sent_tokenize(text)

    # Restore abbreviations after sentence tokenization
    restored_sentences = []

    for sentence in sentences:
        for placeholder, abbreviation in protected.items():
            sentence = sentence.replace(placeholder, abbreviation)

        restored_sentences.append(sentence)

    sentences = restored_sentences

    # Debugging: display detected sentences
    print("\nDetected sentences:")

    for i, sentence in enumerate(sentences, 1):
        print(f"{i}. {sentence}")

    print("\nTotal sentences detected:", len(sentences))

    # Calculate sentence lengths
    sentence_lengths = []

    for sentence in sentences:

        words = WORD_PATTERN.findall(sentence.lower())

        # Remove excluded words
        filtered_words = [
            word for word in words
            if word not in EXCLUDED_WORDS
        ]

        # Ignore sentences containing only excluded words
        if filtered_words:
            sentence_lengths.append(len(filtered_words))

    total_sentences = len(sentence_lengths)

    if total_sentences == 0:
        return {
            "sentence_count": 0,
            "mean": 0,
            "median": 0,
            "standard_deviation": 0
        }

    return {
        "sentence_count": total_sentences,
        "mean": statistics.mean(sentence_lengths),
        "median": statistics.median(sentence_lengths),
        "standard_deviation": (
            statistics.stdev(sentence_lengths)
            if total_sentences > 1 else 0
        )
    }


if __name__ == "__main__":

    result = sentence_length_distribution("sample2.txt")

    print("\n---------- RESULTS ----------")
    print("Sentences included in analysis:", result["sentence_count"])
    print("Mean:", round(result["mean"], 2))
    print("Median:", result["median"])
    print(
        "Standard deviation:",
        round(result["standard_deviation"], 2)
    )
