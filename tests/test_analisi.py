import json

import genera_dati
import pytest

from sicilia import analisi, controlli, dati, viaggi


def recensione(persona, zona, anno, mese, lingua="inglese"):
    return dati.Recensione(1, zona, persona and (persona, None), anno, mese, 5, lingua)


@pytest.fixture(scope="module")
def database(tmp_path_factory):
    file = tmp_path_factory.mktemp("dati") / "recensioni.db"
    genera_dati.genera(file)
    return file


@pytest.fixture(scope="module")
def risultati(database):
    return analisi.analizza(database, analisi.RADICE / "config")


@pytest.mark.parametrize("nome, attesa", [
    ("B&B Al Porto", "B&B e affittacamere"), ("Rooms Teatro", "B&B e affittacamere"),
    ("Masseria del Sole", "Agriturismi e masserie"), ("Grand Hotel & Resort", "Villaggi e resort"),
    ("Albergo Centrale", "Hotel"), ("La Cometa Storta", dati.ALTRA_FORMA), (None, dati.ALTRA_FORMA),
])
def test_tipo_di_struttura(nome, attesa):
    assert dati.forma(nome) == attesa


def test_configurazione_reale():
    zone, localita = dati.leggi_config(analisi.RADICE / "config")
    assert {z.nome for z in zone} == set(localita.values())
    assert {z.etichetta for z in zone} <= set("nseo")
    assert all(35 < z.latitudine < 39 and 11 < z.longitudine < 16 for z in zone)
    # Una frazione e il suo capoluogo sono la stessa tappa.
    assert localita[1183006] == localita[187892] == "Taormina e Naxos"


def test_zona_sconosciuta_rifiutata(tmp_path):
    (tmp_path / "zone.csv").write_text("zona,latitudine,longitudine,etichetta\nEtna,37,15,n\n", encoding="utf-8")
    (tmp_path / "localita.csv").write_text("codice_localita,localita,zona\n1,Prova,Marte\n", encoding="utf-8")
    with pytest.raises(ValueError, match="Marte"):
        dati.leggi_config(tmp_path)


def test_viaggio_a_cavallo_dell_anno():
    viaggio, = viaggi.ricostruisci([recensione("a", "Etna", 2019, 1), recensione("a", "Palermo", 2018, 12)])
    assert viaggio.giro and viaggio.anno == 2018


def test_visite_lontane_sono_viaggi_diversi():
    elenco = viaggi.ricostruisci([recensione("a", "Etna", 2018, m) for m in (4, 5, 6)]
                                 + [recensione("a", "Palermo", 2018, 6)])
    assert [sorted(v.zone) for v in elenco] == [["Etna"], ["Etna", "Palermo"]]


def test_due_hotel_nella_stessa_zona_non_sono_un_giro():
    viaggio, = viaggi.ricostruisci([recensione("a", "Etna", 2018, 6)] * 2)
    assert not viaggio.giro


def test_senza_nome_non_c_e_viaggio():
    assert viaggi.ricostruisci([recensione(None, "Etna", 2018, 6)]) == []


def test_scelta_per_lingua_e_periodo():
    elenco = viaggi.ricostruisci([recensione("a", "Etna", 2018, 6, dati.ITALIANO), recensione("b", "Etna", 2022, 6)])
    assert [v.persona[0] for v in viaggi.scegli(elenco, viaggi.STRANIERE)] == ["b"]
    assert [v.persona[0] for v in viaggi.scegli(elenco, periodo="2017-2019")] == ["a"]
    assert len(viaggi.scegli(elenco)) == 2


def test_riassunto_nasconde_i_numeri_piccoli():
    def gruppo(sigla, n, *zone):
        return [recensione(f"{sigla}{i}", z, 2018, 6) for i in range(n) for z in zone]
    elenco = viaggi.ricostruisci(gruppo("a", 10, "A", "B", "C") + gruppo("b", 9, "A", "D") + gruppo("c", 1, "D"))
    r = viaggi.riassumi(elenco, list("ABCD"))
    assert (r["viaggi"], r["giri"], r["quota"]) == (20, 19, 95.0)
    assert r["zone"] == [19, 10, 10, 0]
    assert r["coppie"] == [[0, 1, 10], [0, 2, 10], [1, 2, 10]]
    assert r["itinerari"] == [[[0, 1, 2], 10]]
    assert r["tappe"] is None


def test_copie_e_righe_senza_data_escluse(database):
    _, localita = dati.leggi_config(analisi.RADICE / "config")
    forme, recensioni = dati.leggi(database, localita)
    persone = {r.persona and r.persona[0] for r in recensioni}
    assert not persone & {"utente_inventato_copia", "utente_inventato_senza_data", "utente_inventato_fuori"}
    assert 99 not in forme and {r.anno for r in recensioni} == set(range(2012, 2024))


def test_i_totali_tornano(risultati):
    viste = risultati["viste"]
    assert sum(risultati["anni"].values()) == sum(z["recensioni"] for z in risultati["zone"]) == risultati["recensioni"]
    for campo in ("viaggi", "giri"):
        tutto = {lingua: v[viaggi.TUTTO][campo] for lingua, v in viste.items()}
        assert tutto[viaggi.TUTTE] == tutto[dati.ITALIANO] + tutto[viaggi.STRANIERE]
        for vista in viste.values():
            assert vista[viaggi.TUTTO][campo] == sum(v[campo] for p, v in vista.items() if p != viaggi.TUTTO)


def test_nei_risultati_niente_persone_o_hotel(risultati):
    testo = json.dumps(risultati, ensure_ascii=False)
    assert "inventat" not in testo.lower()
    assert not any(nome in testo for _, nomi in genera_dati.HOTEL.values() for nome in nomi)


def test_i_giri_non_sono_coincidenze(database):
    _, localita = dati.leggi_config(analisi.RADICE / "config")
    osservata, massimo = controlli.giri_contro_caso(dati.leggi(database, localita)[1], prove=3)
    assert osservata == 100 and massimo < 50
