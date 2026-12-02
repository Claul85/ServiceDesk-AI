"""Mismo preprocesamiento del Avance 2: lowercase, tokenización, stopwords y stemming."""
from nltk.tokenize import wordpunct_tokenize
from nltk.stem import SnowballStemmer

_stemmer = SnowballStemmer("spanish")


def procesar_texto(mensaje, palabras_vacias):
    if not isinstance(mensaje, str):
        raise ValueError("La consulta debe ser texto")
    palabras = wordpunct_tokenize(mensaje.lower())
    filtradas = [p for p in palabras if p not in palabras_vacias]
    return " ".join(_stemmer.stem(p) for p in filtradas)
