from functools import lru_cache

from transformers import pipeline

from pii_gateway.models import Category, Finding

MODEL_ADI = "savasy/bert-base-turkish-ner-cased"
ESIK = 0.7


@lru_cache(maxsize=1)
def _model():
    return pipeline(
        "token-classification",
        model=MODEL_ADI,
        aggregation_strategy="simple",
    )

def kisi_bul(metin: str, esik: float = ESIK) -> list[Finding]:
    bulgular = []
    for e in _model()(metin):
        if e["entity_group"] != "PER" or float(e["score"]) < esik:
            continue
        start, end = _kirp(metin, e["start"], e["end"])
        if end > start:
            bulgular.append(
                Finding(Category.KISI, start, end, metin[start:end], float(e["score"]))
            )
    return bulgular

def _kirp(metin: str, start: int, end: int) -> tuple[int, int]:
    while end > start and metin[end - 1] in " '’":
        end -= 1
    while start < end and metin[start] == " ":
        start += 1
    return start, end



def _kelimeye_genislet(metin: str, start: int, end: int) -> tuple[int, int]:
    while start > 0 and metin[start - 1].isalpha():
        start -= 1
    while end < len(metin) and metin[end].isalpha():
        end += 1
    return start, end
