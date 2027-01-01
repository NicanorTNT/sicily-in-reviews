"""Crea un piccolo database di hotel, utenti e recensioni inventati, in esempio/dati.

Uso:
    python esempio/genera_dati.py

Serve a provare il codice senza distribuire recensioni reali. Le tabelle hanno le stesse colonne usate con i
dati veri. Le località esistono, perché servono ad assegnare la zona. Tutto il resto è inventato.
"""
import random
import sqlite3
from contextlib import closing
from pathlib import Path

DATABASE = Path(__file__).resolve().parent / "dati" / "recensioni.db"

# codice della località: (peso, hotel inventati)
HOTEL = {
    187890: (6, ["B&B del Segnaposto", "Hotel Immaginario"]),
    187892: (7, ["Hotel della Bozza", "Resort Ipotetico"]),
    187891: (5, ["Affittacamere Variabile", "Hotel Collaudo"]),
    194662: (4, ["Masseria del Dato Mancante", "Casa Senza Tipo"]),
    187888: (5, ["Hotel Alfa Beta", "B&B Simulato"]),
    194872: (4, ["Agriturismo Fittizio", "Villaggio Apparente"]),
}
LINGUE = {"Italian": 60, "English": 25, "French": 8, "German": 4, "Dutch": 3}
MESI = [2, 2, 3, 6, 9, 12, 15, 20, 13, 7, 3, 2]
PERSONE, COPIE = 4000, 15


def genera(database):
    caso = random.Random(42)
    hotel, recensioni = [], []
    per_localita = {}
    for codice, (_, nomi) in HOTEL.items():
        per_localita[codice] = range(len(hotel) + 1, len(hotel) + 1 + len(nomi))
        hotel += [(id_, nome, codice) for id_, nome in zip(per_localita[codice], nomi, strict=True)]
    hotel.append((99, "Hotel Fuori Zona", 1))

    def recensione(id_, utente, anno, mese, lingua, copia=0):
        voto = caso.choices([1, 2, 3, 4, 5], [4, 4, 9, 25, 58])[0]
        recensioni.append((id_, utente, "Città Inventata", voto, "Titolo inventato", "Testo inventato.", anno, mese,
                           lingua, copia))

    pesi = [peso for peso, _ in HOTEL.values()]
    for numero in range(PERSONE):
        utente = f"utente_inventato_{numero:05d}"
        lingua = caso.choices(list(LINGUE), LINGUE.values())[0]
        anno, mese = caso.randint(2011, 2024), caso.choices(range(1, 13), MESI)[0]
        tappe = caso.choices([1, 2, 3, 4], [80, 13, 5, 2] if lingua == "Italian" else [55, 25, 13, 7])[0]
        scelte = set(caso.choices(list(HOTEL), pesi, k=tappe))
        for codice in sorted(scelte):
            recensione(caso.choice(per_localita[codice]), utente, anno, mese, lingua)
    for _ in range(COPIE):
        recensione(1, "utente_inventato_copia", 2018, 6, "Italian", copia=1)
    recensione(1, "utente_inventato_senza_data", None, None, "Italian")
    recensione(1, None, 2018, 6, "Italian")
    recensione(99, "utente_inventato_fuori", 2018, 6, "Italian")

    database = Path(database)
    database.parent.mkdir(parents=True, exist_ok=True)
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as db, db:
        db.execute("CREATE TABLE luoghi (id INTEGER PRIMARY KEY, nome TEXT, localita_id INTEGER)")
        db.execute("CREATE TABLE recensioni (luogo_id INTEGER, utente TEXT, provenienza TEXT, voto INTEGER, "
                   "titolo TEXT, testo TEXT, anno_visita INTEGER, mese_visita INTEGER, lingua TEXT, copia INTEGER)")
        db.executemany("INSERT INTO luoghi VALUES (?, ?, ?)", hotel)
        db.executemany("INSERT INTO recensioni VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", recensioni)


if __name__ == "__main__":
    genera(DATABASE)
    print(f"Creato {DATABASE}")
