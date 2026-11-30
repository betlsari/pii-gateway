from pii_gateway.ner import _kirp, kisi_bul


def test_kirp_kesmeyi_atar():
    assert _kirp("Ayşe'ye", 0, 5) == (0, 4)


def test_tam_isim_bulunur():
    b = kisi_bul("Müşteri Ayşe Demir aradı.")
    assert len(b) == 1
    assert b[0].text == "Ayşe Demir"


def test_isim_olmayan_bos():
    assert kisi_bul("Merhaba, yarın toplantı var.") == []