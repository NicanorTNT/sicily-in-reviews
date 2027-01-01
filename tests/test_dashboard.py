import copy
import json
import re

import genera_dati
import pytest

from sicilia import analisi, dashboard, testi


@pytest.fixture(scope="module")
def reali():
    return json.loads(analisi.RISULTATI.read_text(encoding="utf-8"))


def dati_della_pagina(pagina):
    return json.loads(re.search(r'id="dati">(.*?)</script>', pagina, re.S)[1])


def test_pagina_pubblicata_aggiornata(reali):
    pagina = (dashboard.RADICE / "docs" / "index.html").read_text(encoding="utf-8")
    assert pagina == dashboard.crea(reali)
    assert dati_della_pagina(pagina) == reali


def test_pagina_senza_risorse_esterne(reali):
    pagina = dashboard.crea(reali)
    assert not re.search(r'(?:src|href)=(?!"data:image/svg\+xml,)|@import|url\(|fetch\(', pagina)
    assert "Dati inventati" not in pagina


def test_risultati_pubblicati_senza_numeri_piccoli(reali):
    for z in reali["zone"]:
        assert z["recensioni"] >= 10
        assert all(n is None or n >= 10 for serie in z["mesi"] for n in serie)
    for vista in (v for periodi in reali["viste"].values() for v in periodi.values()):
        assert all(n == 0 or n >= 10 for n in vista["zone"])
        assert all(n >= 10 for *_, n in vista["coppie"] + vista["itinerari"])


def test_risultati_pubblicati_solo_con_campi_previsti(reali):
    assert set(reali) == {"recensioni", "hotel", "zone", "anni", "quote", "ospitalita", "viste"}
    assert set(reali["zone"][0]) == {"nome", "latitudine", "longitudine", "etichetta", "hotel", "recensioni", "mesi"}


def test_esempio(tmp_path):
    genera_dati.genera(tmp_path / "recensioni.db")
    risultati = analisi.analizza(tmp_path / "recensioni.db", dashboard.RADICE / "config")
    pagina = dashboard.crea(risultati, esempio=True)
    assert "Dati inventati" in pagina
    assert not re.search(r"__[A-Z]+__", pagina)


def test_una_conclusione_falsa_ferma_la_pagina(reali):
    cambiati = copy.deepcopy(reali)
    cambiati["viste"]["straniere"]["2012-2023"]["quota"] = 5.0
    with pytest.raises(ValueError, match="giro molto più spesso"):
        testi.frasi(cambiati)


def test_segnaposto_mancante():
    with pytest.raises(ValueError, match="__B__"):
        dashboard.riempi("__A__ __B__", {"__A__": "x"})


def test_un_nome_non_puo_chiudere_il_blocco_dati(reali):
    cambiati = copy.deepcopy(reali)
    cambiati["zone"][2]["nome"] = "</script><b>"
    assert dati_della_pagina(dashboard.crea(cambiati))["zone"][2]["nome"] == "</script><b>"
