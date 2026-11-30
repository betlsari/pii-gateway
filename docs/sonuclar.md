# Sonuçlar

> Tüm veri sentetiktir. Sonuçlar gerçek dünya performansını göstermez.

## Sentetik veri (300 örnek)

IBAN, TCKN, TELEFON: 1.00. Veri dedektör kurallarına göre üretildiği için bu başarı kanıtı değildir.
KISI: 0.00, çünkü NER henüz `detect`'e bağlı değil (ayrı ölçülüyor, aşağıya bakın).

## Zor örnekler (12 örnek): önce / sonra

| Kategori | Önce (P/R/F1) | Sonra (P/R/F1) |
|---|---|---|
| IBAN | 0.00 / 0.00 / 0.00 | 1.00 / 1.00 / 1.00 |
| TCKN | 0.67 / 0.67 / 0.67 | 0.67 / 0.67 / 0.67 |
| TELEFON | 0.67 / 0.40 / 0.50 | 0.67 / 0.80 / 0.73 |

Telefon notu: başsız numaraları kabul etmek recall'u 0.40'tan 0.80'e çıkardı.
Başsız bir sipariş numarası (`Sipariş no: 5321234567`) örneği eklenince precision 0.80'den 0.67'ye düştü.
Bu bilinçli bir takas: kaçırmak yanlış alarmdan pahalı olduğu için recall öncelikli.

## NER sonuçları (isimli.json, 200 örnek, eşik 0.7)

| Veri sürümü | P / R / F1 |
|---|---|
| Faker `name()`, unvan etikete dahil | 0.59 / 0.62 / 0.60 |
| Faker `name()`, unvansız etiket + kelime genişletme | 0.84 / 0.88 / 0.86 |
| `first_name + last_name`, %40 unvanlı, unvansız etiket | 0.93 / 0.94 / 0.94 |

Satırlar arasında veri üretimi değiştiği için kıyaslama yapılamaz.
İlk satırdan ikinciye sıçrama ölçüm kuralından geldi (unvan etikete dahil değil), model aynıydı.
Son satırdaki artış modelden değil, verinin kolaylaşmasından gelir.
Veri sentetik ve iki kelimeli isimlerden oluşuyor; tek adlı, ekli ve nadir isimlerde performans daha düşüktür.

## Bilinen sınırlar

- Sabit hatlar kapsam dışı
- Ayrık yazılmış TCKN (`1 0 0 0 ...`) kaçırılıyor
- `Sipariş: 05321234567` telefon sanılıyor (FP)
- Sağlamayı tesadüfen geçen sipariş numarası TCKN sanılıyor (FP)
- NER nadir isimlerde kelime ortasından bölünebiliyor, ilk ad kaçabiliyor (sızıntı riski)
- NER güven eşiği hataları az değiştiriyor: model yanlış bulduklarında da emin
- 12 zor örnek istatistiksel olarak küçük, yüzdeler yön gösterir, kesin değildir