import json
import random
from pathlib import Path
import re

from faker import Faker

from pii_gateway.detectors import iban_gecerli_mi, tckn_gecerli_mi


def tckn_uret(rng: random.Random) -> str:
    d = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(8)]
    d.append((sum(d[0:9:2]) * 7 - sum(d[1:8:2])) % 10)
    d.append(sum(d) % 10)
    return "".join(str(x) for x in d)


def sahte_tckn_uret(rng: random.Random) -> str:
    while True:
        sayi = str(rng.randint(1, 9)) + "".join(
            str(rng.randint(0, 9)) for _ in range(10)
        )
        if not tckn_gecerli_mi(sayi):
            return sayi


def iban_uret(rng: random.Random) -> str:
    bban = "".join(str(rng.randint(0, 9)) for _ in range(22))
    kontrol = 98 - int(bban + "292700") % 97
    return f"TR{kontrol:02d}{bban}"


def sahte_iban_uret(rng: random.Random) -> str:
    while True:
        bban = "".join(str(rng.randint(0, 9)) for _ in range(22))
        iban = f"TR{rng.randint(2, 98):02d}{bban}"
        if not iban_gecerli_mi(iban):
            return iban


def iban_bicimle(iban: str, rng: random.Random) -> str:
    if rng.random() < 0.5:
        return iban
    return " ".join(iban[i:i + 4] for i in range(0, 26, 4))


def telefon_uret(rng: random.Random) -> str:
    op = "5" + f"{rng.randint(0, 99):02d}"
    a = f"{rng.randint(0, 999):03d}"
    b = f"{rng.randint(0, 99):02d}"
    c = f"{rng.randint(0, 99):02d}"
    bicimler = [
        f"0{op}{a}{b}{c}",
        f"0{op} {a} {b} {c}",
        f"+90 {op} {a} {b} {c}",
        f"+90{op}{a}{b}{c}",
        f"0{op}-{a}-{b}-{c}",
        f"(0{op}) {a} {b} {c}",
    ]
    return rng.choice(bicimler)


def siparis_no_uret(rng: random.Random) -> str:
    return "".join(str(rng.randint(0, 9)) for _ in range(15))


SABLONLAR = {
    "tckn": [
        "{isim} için TCKN {} olarak kayıtlı.",
        "Kimlik numaram {}, lütfen kontrol edin.",
        "Müşteri {isim}, TC: {}",
    ],
    "iban": [
        "Ödemeyi {} hesabına yapın.",
        "{isim} adına IBAN: {}",
        "Hesap numarası {} olarak güncellendi.",
    ],
    "telefon": [
        "Beni {} numarasından arayın.",
        "{isim} ile iletişim: {}",
        "Acil durumda {} aranabilir.",
    ],
    "sahte_tckn": [
        "Sipariş kodu {} onaylandı.",
        "Takip numarası: {}",
    ],
    "sahte_iban": [
        "Hatalı IBAN girişi: {}",
    ],
    "siparis": [
        "Sipariş no: {}",
        "Fatura referansı {} işleme alındı.",
    ],
    "temiz": [
        "{isim} yarın toplantıya katılacak.",
        "Raporu cuma gününe kadar göndereceğim.",
    ],
}
ISIM_SABLONLARI = [
    "{isim} yarın toplantıya katılacak.",
    "Müşteri {isim} aradı.",
    "{isim} adına randevu oluşturuldu.",
    "Raporu {isim} hazırladı.",
    "Toplantı notlarını {isim} paylaştı.",
]

TEMIZ_SABLONLAR = [
    "Merhaba, yarın toplantı var.",
    "Raporu cuma gününe kadar göndereceğim.",
    "Sipariş durumu kontrol edildi.",
]
UNVAN_HAVUZU = ["Dr.", "Prof. Dr.", "Av.", "Doç. Dr.", "Arş. Gör.", "Öğr. Gör.", "Uzm.", "Bay", "Bayan"]


def isim_uret(fake, rng: random.Random) -> tuple[str, str]:
    """(unvan_oneki, isim) döner. Unvan etikete girmez."""
    isim = f"{fake.first_name()} {fake.last_name()}"
    if rng.random() < 0.4:
        return rng.choice(UNVAN_HAVUZU) + " ", isim
    return "", isim




def olustur(sablon, degerler, isim, unvan=""):
    degerler = list(degerler)
    metin = ""
    etiketler = []
    son = 0
    for m in re.finditer(r"\{isim\}|\{\}", sablon):
        metin += sablon[son:m.start()]
        if m.group() == "{isim}":
            metin += unvan          # unvan metne girer, etikete girmez
            kategori, deger = "KISI", isim
        else:
            kategori, deger = degerler.pop(0)
        if kategori is not None and deger:
            etiketler.append(
                {"kategori": kategori, "start": len(metin), "end": len(metin) + len(deger)}
            )
        metin += deger
        son = m.end()
    metin += sablon[son:]
    return {"metin": metin, "etiketler": etiketler}

def isimli_uret(adet: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    fake = Faker("tr_TR")
    Faker.seed(seed)
    sonuc = []
    for _ in range(adet):
        if rng.random() < 0.85:
            sablon = rng.choice(ISIM_SABLONLARI)
            unvan, isim = isim_uret(fake, rng)
            sonuc.append(olustur(sablon, [], isim, unvan))
        else:
            sonuc.append(olustur(rng.choice(TEMIZ_SABLONLAR), [], ""))
    return sonuc

def uret(adet: int, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    fake = Faker("tr_TR")
    Faker.seed(seed)
    turler = list(SABLONLAR)
    sonuc = []
    for _ in range(adet):
        tur = rng.choice(turler)
        sablon = rng.choice(SABLONLAR[tur])
        unvan, isim = isim_uret(fake, rng)
        if tur == "tckn":
            degerler = [("TCKN", tckn_uret(rng))]
        elif tur == "iban":
            degerler = [("IBAN", iban_bicimle(iban_uret(rng), rng))]
        elif tur == "telefon":
            degerler = [("TELEFON", telefon_uret(rng))]
        elif tur == "sahte_tckn":
            degerler = [(None, sahte_tckn_uret(rng))]
        elif tur == "sahte_iban":
            degerler = [(None, iban_bicimle(sahte_iban_uret(rng), rng))]
        elif tur == "siparis":
            degerler = [(None, siparis_no_uret(rng))]
        else:
            degerler = []
        sonuc.append(olustur(sablon, degerler, isim, unvan))
    return sonuc


def main() -> None:
    veri = uret(300)
    yol = Path("data/sentetik.json")
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(veri)} örnek yazıldı: {yol}")
    isimli = isimli_uret(200)
    Path("data/isimli.json").write_text(
        json.dumps(isimli, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(f"{len(isimli)} isimli örnek yazıldı: data/isimli.json")


if __name__ == "__main__":
    main()




