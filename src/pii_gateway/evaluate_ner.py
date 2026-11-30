import json
import sys
from pathlib import Path

from pii_gateway.metrics import olc
from pii_gateway.ner import kisi_bul


def olc_hesapla(ornekler: list[dict], esik: float) -> dict:
    tp = fp = fn = 0
    for o in ornekler:
        gercek = {(e["start"], e["end"]) for e in o["etiketler"] if e["kategori"] == "KISI"}
        bulunan = {(b.start, b.end) for b in kisi_bul(o["metin"], esik)}
        tp += len(gercek & bulunan)
        fp += len(bulunan - gercek)
        fn += len(gercek - bulunan)
    return {"tp": tp, "fp": fp, "fn": fn, **olc(tp, fp, fn)}


def main() -> None:
    yol = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/isimli.json")
    ornekler = json.loads(yol.read_text(encoding="utf-8"))
    print(f"{len(ornekler)} örnek: {yol}")
    print(f"{'esik':>5}{'TP':>5}{'FP':>5}{'FN':>5}{'prec':>7}{'recall':>8}{'f1':>7}")
    for esik in (0.5, 0.7, 0.8, 0.9):
        r = olc_hesapla(ornekler, esik)
        print(
            f"{esik:>5}{r['tp']:>5}{r['fp']:>5}{r['fn']:>5}"
            f"{r['precision']:>7.2f}{r['recall']:>8.2f}{r['f1']:>7.2f}"
        )


if __name__ == "__main__":
    main()