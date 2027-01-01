"""Riduce le recensioni a risultati aggregati, in risultati/sicilia.json.

Il file non contiene recensioni, utenti né hotel, e nessun numero che descriva meno di 10 persone:
per questo si può pubblicare, e basta a ricostruire la pagina.

Uso:
    python -m sicilia.analisi --db FILE [--out FILE]
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from . import dati, viaggi

RADICE = Path(__file__).resolve().parent.parent
RISULTATI = RADICE / "risultati" / "sicilia.json"


def mesi(recensioni):
    """Per ogni zona, le recensioni di ciascun mese: prima quelle in italiano, poi le altre."""
    conteggi = defaultdict(lambda: [[0] * 12, [0] * 12])
    for r in recensioni:
        conteggi[r.zona][r.lingua != dati.ITALIANO][r.mese - 1] += 1
    return conteggi


def nascondi(numeri):
    """Toglie i numeri troppo piccoli: None vuol dire "pochi", non zero."""
    return [n if n >= viaggi.MINIMO_PERSONE else None for n in numeri]


def ospitalita(recensioni, forme):
    """Per ogni tipo di struttura: quante sono, quante recensioni e come si dividono i voti da 1 a 5."""
    voti, strutture = defaultdict(Counter), defaultdict(set)
    for r in recensioni:
        voti[forme[r.hotel]][r.voto] += 1
        strutture[forme[r.hotel]].add(r.hotel)
    righe = []
    for forma in [*dati.FORME, dati.ALTRA_FORMA]:
        n = voti[forma].total()
        if n >= viaggi.MINIMO_PERSONE:
            righe.append({"forma": forma, "strutture": len(strutture[forma]), "recensioni": n,
                          "voto": round(sum(v * k for v, k in voti[forma].items()) / n, 2),
                          "voti": [viaggi.percentuale(voti[forma][v], n) for v in range(1, 6)]})
    return righe


def analizza(database, cartella_config):
    zone, localita = dati.leggi_config(cartella_config)
    forme, recensioni = dati.leggi(database, localita)
    nomi = [z.nome for z in zone]
    tutti = viaggi.ricostruisci(recensioni)
    per_zona, per_mese = Counter(r.zona for r in recensioni), mesi(recensioni)
    hotel = Counter(z for _, z in {(r.hotel, r.zona) for r in recensioni})
    return {
        "recensioni": len(recensioni),
        "hotel": sum(hotel.values()),
        "zone": [{**z._asdict(), "hotel": hotel[z.nome], "recensioni": per_zona[z.nome],
                  "mesi": [nascondi(serie) for serie in per_mese[z.nome]]} for z in zone],
        "anni": {str(a): n for a, n in sorted(Counter(r.anno for r in recensioni).items())},
        "quote": {lingua: viaggi.quota_per_anno(viaggi.scegli(tutti, lingua))
                  for lingua in (dati.ITALIANO, viaggi.STRANIERE)},
        "ospitalita": ospitalita(recensioni, forme),
        "viste": {lingua: {periodo: viaggi.riassumi(viaggi.scegli(tutti, lingua, periodo), nomi)
                           for periodo in viaggi.PERIODI} for lingua in viaggi.LINGUE},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True, help="database SQLite")
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    parser.add_argument("--out", type=Path, default=RISULTATI)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error(f"{args.db} non esiste")
    risultati = analizza(args.db, args.config)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(risultati, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8",
                        newline="\n")
    print(f"Creato {args.out}: {risultati['recensioni']} recensioni ridotte a "
          f"{args.out.stat().st_size / 1e3:.0f} KB di risultati")


if __name__ == "__main__":
    main()
