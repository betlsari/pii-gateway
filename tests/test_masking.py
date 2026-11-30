from pii_gateway.detectors import detect
from pii_gateway.masking import geri_doldur, maskele


def test_maskele_tek_deger():
    metin = "TCKN 10000000146 kayıtlı."
    maskeli, kasa = maskele(metin, detect(metin))
    assert maskeli == "TCKN [TCKN_1] kayıtlı."
    assert kasa == {"[TCKN_1]": "10000000146"}


def test_ayni_deger_ayni_etiket():
    metin = "A: 10000000146, B: 10000000146"
    maskeli, kasa = maskele(metin, detect(metin))
    assert maskeli == "A: [TCKN_1], B: [TCKN_1]"
    assert len(kasa) == 1


def test_farkli_degerler_farkli_etiket():
    metin = "10000000146 ve 12345678950"
    maskeli, _ = maskele(metin, detect(metin))
    assert maskeli == "[TCKN_1] ve [TCKN_2]"


def test_cok_turlu_maskeleme():
    metin = "TCKN 10000000146, tel 0532 123 45 67."
    maskeli, kasa = maskele(metin, detect(metin))
    assert maskeli == "TCKN [TCKN_1], tel [TELEFON_1]."
    assert kasa["[TELEFON_1]"] == "0532 123 45 67"


def test_geri_doldurma_gidis_donus():
    metin = "TCKN 10000000146, tel 0532 123 45 67."
    maskeli, kasa = maskele(metin, detect(metin))
    assert geri_doldur(maskeli, kasa) == metin


def test_bilinmeyen_etiket_oldugu_gibi_kalir():
    assert geri_doldur("Merhaba [TCKN_9]", {}) == "Merhaba [TCKN_9]"