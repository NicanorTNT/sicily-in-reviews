"""Crea la pagina in un unico file HTML a partire dai risultati aggregati.

Uso:
    python -m sicilia.dashboard               risultati reali, in docs/index.html
    python -m sicilia.dashboard --esempio     dati inventati, in esempio/dati/index.html (esclusa da Git)
"""
import argparse
import json
import re
from pathlib import Path

from . import analisi, testi

RADICE = Path(__file__).resolve().parent.parent
ESEMPIO = RADICE / "esempio" / "dati"
SCRIPT = ("costa.js", "carta.js", "sezioni.js")
AVVISO = '<p class="avviso"><strong>Dati inventati.</strong> Questa pagina serve solo a provare il codice.</p>'


def crea(risultati, esempio=False):
    web = RADICE / "web"
    parti = {
        "__CSS__": (web / "stile.css").read_text(encoding="utf-8"),
        "__JS__": "\n".join((web / nome).read_text(encoding="utf-8") for nome in SCRIPT),
        "__AVVISO__": AVVISO if esempio else "",
        "__RECENSIONI__": testi.intero(risultati["recensioni"]),
        "__HOTEL__": testi.intero(risultati["hotel"]),
        # "<" va protetto, altrimenti un nome con "</script>" chiuderebbe il blocco dati.
        "__DATI__": json.dumps(risultati, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        **(testi.frasi_esempio if esempio else testi.frasi)(risultati),
    }
    return riempi((web / "template.html").read_text(encoding="utf-8"), parti)


def riempi(modello, parti):
    """Sostituisce i segnaposto in un solo passaggio, senza toccare i testi appena inseriti."""
    presenti = set(re.findall(r"__[A-Z]+__", modello))
    if presenti != parti.keys():
        raise ValueError(f"segnaposto non corrispondenti: {sorted(presenti ^ parti.keys())}")
    return re.sub(r"__[A-Z]+__", lambda m: parti[m.group()], modello)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--esempio", action="store_true", help="usa il database di esempio/genera_dati.py")
    args = parser.parse_args()
    if args.esempio:
        database, uscita = ESEMPIO / "recensioni.db", ESEMPIO / "index.html"
        if not database.is_file():
            parser.error("prima va eseguito: python esempio/genera_dati.py")
        risultati = analisi.analizza(database, RADICE / "config")
    else:
        uscita = RADICE / "docs" / "index.html"
        risultati = json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))
    uscita.parent.mkdir(parents=True, exist_ok=True)
    uscita.write_text(crea(risultati, args.esempio), encoding="utf-8", newline="\n")
    print(f"Creata {uscita} ({uscita.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    main()
