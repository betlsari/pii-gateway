from dataclasses import dataclass
from enum import Enum


class Category(Enum):
    TCKN = "TCKN"
    IBAN = "IBAN"
    TELEFON = "TELEFON"
    KISI = "KISI"


@dataclass
class Finding:
    category: Category
    start: int
    end: int
    text: str
    confidence: float