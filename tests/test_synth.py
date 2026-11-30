import random

from pii_gateway.detectors import iban_gecerli_mi, tckn_gecerli_mi
from pii_gateway.synth import iban_uret, tckn_uret, uret
from pii_gateway.synth import olustur

def test_uretilen_tckn_gecerli():
    rng = random.Random(1)
    for _ in range(200):
        assert tckn_gecerli_mi(tckn_uret(rng))


def test_uretilen_iban_gecerli():
    rng = random.Random(1)
    for _ in range(200):
        assert iban_gecerli_mi(iban_uret(rng))


def test_etiket_konumlari_dogru_ve_tekrarlanabilir():
    veri = uret(100, seed=7)
    assert veri == uret(100, seed=7)
    for ornek in veri:
        for e in ornek["etiketler"]:
            parca = ornek["metin"][e["start"]:e["end"]]
            assert len(parca) > 0




def test_isim_etiketlenir():
    o = olustur("{isim} aradı.", [], "Ayşe Demir")
    assert o["metin"] == "Ayşe Demir aradı."
    assert o["etiketler"] == [{"kategori": "KISI", "start": 0, "end": 10}]


def test_isim_ve_deger_birlikte():
    o = olustur("{isim}, TC: {}", [("TCKN", "10000000146")], "Ali Veli")
    assert o["metin"] == "Ali Veli, TC: 10000000146"
    assert o["etiketler"][0] == {"kategori": "KISI", "start": 0, "end": 8}
    assert o["etiketler"][1] == {"kategori": "TCKN", "start": 14, "end": 25}


def test_unvan_etikete_girmez():
    o = olustur("{isim} aradı.", [], "Ayşe Demir", "Dr. ")
    assert o["metin"] == "Dr. Ayşe Demir aradı."
    assert o["etiketler"] == [{"kategori": "KISI", "start": 4, "end": 14}]