"""Ricostruisce i viaggi: gli hotel recensiti dalla stessa persona nello stesso mese o in due mesi di fila."""
from collections import Counter, defaultdict
from itertools import combinations
from typing import NamedTuple

from . import dati

# Sotto questa soglia un numero non viene mai scritto nei risultati: potrebbe descrivere poche persone.
MINIMO_PERSONE = 10
# Con pochi giri le percentuali cambiano per caso: la pagina le mostra solo da qui in su.
MINIMO_GIRI = 100

TUTTO = "2012-2023"
PERIODI = {TUTTO: (2012, 2023), "2012-2016": (2012, 2016), "2017-2019": (2017, 2019), "2020-2021": (2020, 2021),
           "2022-2023": (2022, 2023)}
TUTTE, STRANIERE = "tutte", "straniere"
LINGUE = [TUTTE, dati.ITALIANO, STRANIERE, "inglese", "francese", "tedesco", "spagnolo"]


class Viaggio(NamedTuple):
    persona: tuple
    zone: frozenset
    inizio: int
    lingua: str

    @property
    def anno(self):
        return self.inizio // 12

    @property
    def giro(self):
        """Un viaggio è un giro quando la persona ha dormito in almeno due zone."""
        return len(self.zone) > 1


def ricostruisci(recensioni):
    """Un viaggio comincia con la prima recensione e comprende quelle dello stesso mese e del mese dopo."""
    soggiorni = defaultdict(list)
    for r in recensioni:
        if r.persona:
            soggiorni[r.persona].append((r.momento, r.zona, r.lingua))
    viaggi = []
    for persona, elenco in soggiorni.items():
        resto = sorted(elenco)
        while resto:
            inizio, _, lingua = resto[0]
            dentro = [s for s in resto if s[0] <= inizio + 1]
            viaggi.append(Viaggio(persona, frozenset(zona for _, zona, _ in dentro), inizio, lingua))
            resto = resto[len(dentro):]
    return viaggi


def scegli(viaggi, lingua=TUTTE, periodo=TUTTO):
    """I viaggi di una lingua e di un periodo."""
    primo, ultimo = PERIODI[periodo]
    return [v for v in viaggi if primo <= v.anno <= ultimo and (
        lingua in (TUTTE, v.lingua) or (lingua == STRANIERE and v.lingua != dati.ITALIANO))]


def percentuale(parte, totale):
    return round(100 * parte / totale, 1) if totale else None


def quota_per_anno(viaggi):
    """La percentuale di giri in ogni anno, None quando i giri sono troppo pochi."""
    totali, giri = Counter(v.anno for v in viaggi), Counter(v.anno for v in viaggi if v.giro)
    return [percentuale(giri[a], totali[a]) if giri[a] >= MINIMO_PERSONE else None
            for a in range(dati.PRIMO_ANNO, dati.ULTIMO_ANNO + 1)]


def riassumi(viaggi, nomi_zone, itinerari=12):
    """Conta i giri, le zone che ne fanno parte, le coppie di zone e gli itinerari completi più frequenti."""
    giri = [v for v in viaggi if v.giro]
    indice = {nome: i for i, nome in enumerate(nomi_zone)}
    zone, coppie, percorsi = Counter(), Counter(), Counter()
    for v in giri:
        tappe = sorted(indice[z] for z in v.zone)
        zone.update(tappe)
        coppie.update(combinations(tappe, 2))
        percorsi[tuple(tappe)] += 1
    # A parità di numero vale l'ordine delle zone, così il risultato non cambia da un'esecuzione all'altra.
    frequenti = sorted(((n, t) for t, n in percorsi.items() if n >= MINIMO_PERSONE and len(t) > 2),
                       key=lambda x: (-x[0], x[1]))
    return {
        "viaggi": len(viaggi), "giri": len(giri), "quota": percentuale(len(giri), len(viaggi)),
        "zone": [zone[i] if zone[i] >= MINIMO_PERSONE else 0 for i in range(len(nomi_zone))],
        "coppie": [[a, b, n] for (a, b), n in sorted(coppie.items()) if n >= MINIMO_PERSONE],
        "itinerari": [[list(t), n] for n, t in frequenti[:itinerari]],
        "tappe": [percentuale(sum(len(v.zone) == k if k < 5 else len(v.zone) >= 5 for v in giri), len(giri))
                  for k in (2, 3, 4, 5)] if len(giri) >= MINIMO_GIRI else None,
    }
