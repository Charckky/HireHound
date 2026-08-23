import spacy
from nltk.corpus import stopwords
import string

nlp = spacy.load("en_core_web_sm")
stop_words = set(stopwords.words("english"))

def clean_text(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))

    doc = nlp(text)
    tokens = []
    for token in doc:
        if token.text.strip() == "":
            continue
        if token.text in stop_words:
            continue
        tokens.append(token.lemma_)

    return " ".join(tokens)