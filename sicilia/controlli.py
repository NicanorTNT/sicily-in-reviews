"""Controllo citato nel README: i giri sono viaggi veri o coincidenze?

Uso:
    python -m sicilia.controlli --db FILE
"""
import argparse
from collections import defaultdict
from pathlib import Path

import numpy as np

from . import dati, viaggi

RADICE = Path(__file__).resolve().parent.parent
PROVE = 20


def giri_contro_caso(recensioni, prove=PROVE):
    """Tra chi ha dormito in più zone, quanti l'hanno fatto in uno stesso viaggio.

    Il confronto rimescola le date tra le recensioni della stessa zona, che così conserva la sua stagione.
    Restituisce la quota osservata e la più alta ottenuta per caso, in %.
    """
    zone = defaultdict(set)
    for r in recensioni:
        zone[r.persona].add(r.zona)
    scelte = [r for r in recensioni if r.persona and len(zone[r.persona]) > 1]
    persone = len({r.persona for r in scelte})
    per_zona = defaultdict(list)
    for i, r in enumerate(scelte):
        per_zona[r.zona].append(i)

    def quota(date):
        prova = [r._replace(anno=d // 12, mese=d % 12 + 1) for r, d in zip(scelte, date, strict=True)]
        return 100 * len({v.persona for v in viaggi.ricostruisci(prova) if v.giro}) / persone

    vere = np.array([r.momento for r in scelte])
    casuale, massimo = np.random.default_rng(1), 0.0
    for _ in range(prove):
        date = vere.copy()
        for indici in per_zona.values():
            date[indici] = casuale.permutation(vere[indici])
        massimo = max(massimo, quota(date.tolist()))
    return quota(vere.tolist()), massimo


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--config", type=Path, default=RADICE / "config")
    args = parser.parse_args()
    _, localita = dati.leggi_config(args.config)
    _, recensioni = dati.leggi(args.db, localita)
    osservata, massimo = giri_contro_caso(recensioni)
    print(f"Chi ha dormito in più zone, nello stesso viaggio: {osservata:.1f}% (massimo per caso {massimo:.1f}%)")


if __name__ == "__main__":
    main()
