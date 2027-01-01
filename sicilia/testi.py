"""Scrive le frasi della pagina a partire dai risultati e si ferma se una conclusione non è più vera."""
from math import cos, hypot, radians

from . import dati, viaggi

LINGUE = (dati.ITALIANO, viaggi.STRANIERE)


def verifica(condizione, conclusione):
    if not condizione:
        raise ValueError(f"i dati non confermano più che {conclusione}")


def intero(n):
    return f"{n:,}".replace(",", ".")


def decimale(n, cifre=1):
    return f"{n:.{cifre}f}".replace(".", ",")


def coppia_principale(risultati, lingua):
    """Le due zone unite dal maggior numero di giri: ("A con B", distanza in km in linea d'aria)."""
    a, b, _ = max(risultati["viste"][lingua][viaggi.TUTTO]["coppie"], key=lambda c: c[2])
    a, b = risultati["zone"][a], risultati["zone"][b]
    est = (a["longitudine"] - b["longitudine"]) * cos(radians(a["latitudine"]))
    return f"{a['nome']} con {b['nome']}", 111 * hypot(a["latitudine"] - b["latitudine"], est)


def quota_mesi(risultati, lingua, mesi):
    """Quante recensioni, in %, riguardano soggiorni nei mesi indicati (da 1 a 12)."""
    serie = [z["mesi"][LINGUE.index(lingua)] for z in risultati["zone"]]
    totale = sum(n or 0 for s in serie for n in s)
    return 100 * sum(s[m - 1] or 0 for s in serie for m in mesi) / totale


def frasi(risultati):
    """Le conclusioni sui dati reali. Con dati diversi potrebbero essere false: per questo vengono verificate."""
    viste = risultati["viste"]
    ita, stra = (viste[lingua] for lingua in LINGUE)
    quote = [v[viaggi.TUTTO]["quota"] for v in (ita, stra)]
    verifica(quote[1] > 1.8 * quote[0], "chi scrive in altre lingue fa il giro molto più spesso")
    prima, dopo = "2012-2016", "2022-2023"
    for vista in (ita, stra):
        verifica(vista[dopo]["quota"] < 0.7 * vista[prima]["quota"], "i giri sono diminuiti")
    lunghi = [100 - v[viaggi.TUTTO]["tappe"][0] for v in (ita, stra)]
    verifica(lunghi[1] > 1.5 * lunghi[0], "i giri degli stranieri hanno più tappe")
    estate = [quota_mesi(risultati, lingua, (7, 8)) for lingua in LINGUE]
    mezza = [quota_mesi(risultati, lingua, (4, 5, 9, 10)) for lingua in LINGUE]
    verifica(estate[0] > 1.4 * estate[1] and mezza[1] > 1.4 * mezza[0], "le stagioni sono diverse")
    vicina, lontana = (coppia_principale(risultati, lingua) for lingua in LINGUE)
    verifica(vicina[1] < 80 and lontana[1] > 150, "gli stranieri attraversano l'isola e gli italiani no")
    forme = {o["forma"]: o for o in risultati["ospitalita"]}
    bb, hotel = forme["B&B e affittacamere"], forme["Hotel"]
    verifica(bb["voto"] == max(o["voto"] for o in forme.values()), "i B&B hanno il voto più alto")
    return {
        "__APERTURA__": f"Tra i viaggi raccontati in una lingua straniera, il {quote[1]:.0f}% tocca almeno due zone "
                        f"dell'isola. Tra quelli raccontati in italiano, il {quote[0]:.0f}%.",
        "__COPPIE__": f"Gli italiani uniscono soprattutto {vicina[0]}, che sono vicine, gli stranieri "
                      f"{lontana[0]}, da un capo all'altro dell'isola.",
        "__CALO__": f"La quota di giri scende in entrambi i gruppi: da {decimale(stra[prima]['quota'])}% nel {prima} "
                    f"a {decimale(stra[dopo]['quota'])}% nel {dopo} per gli stranieri, da "
                    f"{decimale(ita[prima]['quota'])}% a {decimale(ita[dopo]['quota'])}% per gli italiani. Può voler "
                    "dire che si gira meno, oppure che chi gira recensisce meno hotel: questi dati non lo distinguono.",
        "__LUNGHI__": f"Il {lunghi[1]:.0f}% dei giri degli stranieri tocca tre zone o più, contro il {lunghi[0]:.0f}% "
                      "di quelli degli italiani.",
        "__STAGIONI__": f"Luglio e agosto raccolgono il {estate[0]:.0f}% dei soggiorni raccontati in italiano e il "
                        f"{estate[1]:.0f}% degli altri. In aprile, maggio, settembre e ottobre le parti si invertono: "
                        f"{mezza[0]:.0f}% contro {mezza[1]:.0f}%.",
        "__OSPITI__": f"I B&B e gli affittacamere hanno in media {decimale(bb['voto'], 2)}, gli hotel "
                      f"{decimale(hotel['voto'], 2)}. Chi sceglie un B&B ha però aspettative diverse da chi sceglie "
                      "un hotel.",
    }


def frasi_esempio(_):
    """Con dati inventati non c'è nessuna conclusione da trarre."""
    return dict.fromkeys(("__APERTURA__", "__COPPIE__", "__CALO__", "__LUNGHI__", "__STAGIONI__", "__OSPITI__"),
                         "Con i dati reali qui compare un'osservazione.")
