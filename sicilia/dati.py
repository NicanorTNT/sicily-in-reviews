"""Legge hotel e recensioni dal database e assegna a ogni recensione una zona della Sicilia e una lingua.

Il database SQLite ha due tabelle, `luoghi` e `recensioni`. La colonna `copia` vale 1 quando la stessa
recensione è stata raccolta due volte per lo stesso hotel: le copie non vengono lette.
"""
import csv
import re
import sqlite3
from pathlib import Path
from typing import NamedTuple

# Prima del 2012 le recensioni sono poche; la raccolta è finita a febbraio 2024.
PRIMO_ANNO, ULTIMO_ANNO = 2012, 2023

ITALIANO, ALTRE = "italiano", "altre lingue"
LINGUE = {"Italian": ITALIANO, "English": "inglese", "French": "francese", "German": "tedesco", "Spanish": "spagnolo"}

# Il tipo di struttura si ricava dal nome: vale la prima voce che corrisponde.
FORME = {
    "B&B e affittacamere": r"\bb ?& ?b\b|\bbed\b|affittacamere|\brooms?\b|guest ?house|camere",
    "Agriturismi e masserie": r"agrituris|masseria|baglio|tenuta|\bfeudo",
    "Villaggi e resort": r"resort|villaggio|village|\bclub\b|residence",
    "Hotel": r"hotel|albergo|palace",
}
ALTRA_FORMA = "Non riconosciuto"


class Zona(NamedTuple):
    nome: str
    latitudine: float
    longitudine: float
    etichetta: str  # lato del punto su cui scrivere il nome: n, s, e, o


class Recensione(NamedTuple):
    hotel: int
    zona: str
    persona: tuple | None  # nome del profilo e provenienza, None se manca il nome
    anno: int
    mese: int
    voto: int
    lingua: str

    @property
    def momento(self):
        """Mesi trascorsi dall'anno zero: due mesi di fila differiscono di 1, anche tra dicembre e gennaio."""
        return self.anno * 12 + self.mese - 1


def leggi_config(cartella):
    """Restituisce ([Zona], {codice della località: nome della zona})."""
    def righe(nome):
        with open(Path(cartella) / nome, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))

    zone = [Zona(r["zona"], float(r["latitudine"]), float(r["longitudine"]), r["etichetta"])
            for r in righe("zone.csv")]
    localita = {int(r["codice_localita"]): r["zona"] for r in righe("localita.csv")}
    sconosciute = set(localita.values()) - {z.nome for z in zone}
    if sconosciute:
        raise ValueError(f"zone non previste: {sorted(sconosciute)}")
    return zone, localita


def forma(nome):
    """'B&B Al Porto' -> 'B&B e affittacamere'."""
    return next((f for f, modello in FORME.items() if re.search(modello, (nome or "").lower())), ALTRA_FORMA)


def leggi(database, localita):
    """Restituisce ({id dell'hotel: tipo di struttura}, [Recensione]) per le visite nel periodo."""
    # Sola lettura: il database originale non può essere modificato per errore.
    connessione = sqlite3.connect(f"{Path(database).resolve().as_uri()}?mode=ro&immutable=1", uri=True)
    try:
        zona, forme = {}, {}
        for id_, nome, codice in connessione.execute("SELECT id, nome, localita_id FROM luoghi"):
            if codice in localita:
                zona[id_], forme[id_] = localita[codice], forma(nome)
        recensioni = [
            Recensione(id_, zona[id_], (utente, provenienza) if utente else None, anno, mese, voto,
                       LINGUE.get(lingua, ALTRE))
            for id_, utente, provenienza, anno, mese, voto, lingua, copia in connessione.execute(
                "SELECT luogo_id, utente, provenienza, anno_visita, mese_visita, voto, lingua, copia FROM recensioni")
            if not copia and id_ in zona and anno and mese and PRIMO_ANNO <= anno <= ULTIMO_ANNO]
    finally:
        connessione.close()
    return forme, recensioni
