import re

from pii_gateway.models import Finding


def maskele(metin: str, bulgular: list[Finding]) -> tuple[str, dict[str, str]]:
    kasa: dict[str, str] = {}
    deger_etiket: dict[tuple[str, str], str] = {}
    sayaclar: dict[str, int] = {}

    # Etiketleri metindeki sıraya göre numaralandır
    for b in sorted(bulgular, key=lambda b: b.start):
        anahtar = (b.category.value, b.text)
        if anahtar not in deger_etiket:
            sayaclar[b.category.value] = sayaclar.get(b.category.value, 0) + 1
            etiket = f"[{b.category.value}_{sayaclar[b.category.value]}]"
            deger_etiket[anahtar] = etiket
            kasa[etiket] = b.text

    # Sondan başa değiştir: konumlar kaymasın
    sonuc = metin
    for b in sorted(bulgular, key=lambda b: b.start, reverse=True):
        etiket = deger_etiket[(b.category.value, b.text)]
        sonuc = sonuc[: b.start] + etiket + sonuc[b.end :]
    return sonuc, kasa


def geri_doldur(cevap: str, kasa: dict[str, str]) -> str:
    return re.sub(
        r"\[[A-Z]+_\d+\]",
        lambda m: kasa.get(m.group(), m.group()),
        cevap,
    )