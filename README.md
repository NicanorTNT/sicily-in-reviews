# Chi fa il giro della Sicilia?

Una carta dei percorsi tra 27 zone dell'isola, ricavata da 634.911 recensioni di 2.634 strutture ricettive su TripAdvisor (2012-2023).

## The story, in English

Sicily is big enough to tour and pleasant enough to stay put. Which one do people do? Nobody publishes that, but hotel reviews leave a trace: when the same person reviews a hotel in Palermo and one in Taormina in the same month, they probably slept in both.

I used that trace to rebuild about 545,000 trips and draw them as a road map. Pick a place and a road sign tells you where the same travellers also slept.

Three things stood out. Trips told in a foreign language cover at least two areas 16% of the time, against 7% for those told in Italian. Foreign visitors link Palermo with Taormina, at opposite ends of the island, while Italians mostly link Ragusa with nearby Siracusa. And the share of touring trips has halved since 2012-2016, although these data cannot say whether people tour less or just review fewer of the hotels they stay in.

To check that these trips are real and not coincidences, I shuffled the dates among reviews of the same area. Among people who slept in more than one area, 65% did so within a single trip. By chance alone it would be 11% at most.

## La carta

![Carta della Sicilia con le tratte più frequenti e il cartello delle zone più visitate](docs/immagini/carta.jpg)

Si scelgono la lingua, gli anni e la zona di partenza. Il cartello dice, su 100 giri che passano da lì, quanti dormono anche altrove, e la freccia indica la direzione.

![Le tratte che partono da Taormina e il cartello con le altre tappe](docs/immagini/taormina.jpg)

La pagina è un unico file, [docs/index.html](docs/index.html), senza librerie esterne. Mostra i **risultati reali, ma solo come totali**: non contiene recensioni, utenti o nomi di hotel.

## Risultati

- **Gli stranieri girano di più.** Il 16,0% dei viaggi raccontati in un'altra lingua tocca almeno due zone, contro il 7,3% di quelli raccontati in italiano. Più di un giro straniero su tre (37%) ne tocca almeno tre, contro uno su cinque tra gli italiani.
- **Percorsi diversi.** La coppia più frequente tra gli stranieri è Palermo con Taormina, da un capo all'altro dell'isola. Tra gli italiani è Ragusa e Modica con Siracusa, che sono vicine.
- **La quota di giri si è dimezzata.** Dal 2012-2016 al 2022-2023 passa da 18,4% a 9,4% tra gli stranieri e da 8,6% a 3,6% tra gli italiani. Può voler dire che si gira meno, oppure che chi gira recensisce meno hotel.
- **Due calendari.** Luglio e agosto raccolgono il 44% dei soggiorni degli italiani e il 27% di quelli degli stranieri. In aprile, maggio, settembre e ottobre è il contrario: 30% contro 48%.
- **Dove ci si trova meglio.** I B&B e gli affittacamere hanno in media 4,75, gli hotel 4,24 e i villaggi 4,22.

![Il calendario delle zone, mese per mese](docs/immagini/calendario.jpg)

## Sono viaggi veri?

Due recensioni nello stesso mese potrebbero essere una coincidenza. Per capirlo ho rimescolato le date tra le recensioni della stessa zona, così ogni zona conserva la sua stagione, e ho contato di nuovo:

| Tra chi ha dormito in più zone | Nello stesso viaggio |
|---|---:|
| Dati reali | 64,6% |
| Massimo in 20 prove casuali | 10,5% |

## Scelte sui dati

- **Viaggio.** Comprende gli hotel recensiti dalla stessa persona nello stesso mese o nel mese dopo. È un giro se tocca almeno due zone.
- **Persona.** È riconosciuta dal nome del profilo insieme alla provenienza.
- **Zone.** Le 287 [località](config/localita.csv) sono raggruppate a mano in 27 [zone](config/zone.csv): dormire a Taormina e poi a Giardini Naxos non è un giro.
- **Ordine delle tappe.** Di ogni soggiorno si conosce solo il mese. Le tappe sono quindi elencate in ordine geografico, non in quello del viaggio.
- **Copie.** 5.865 recensioni erano state raccolte due volte: contano una volta sola.
- **Tipo di struttura.** È ricavato dal nome. Per un terzo delle strutture il nome non lo dice.
- **Numeri piccoli.** Quelli sotto 10 non compaiono, né nella pagina né nei [risultati](risultati/sicilia.json).

## Come funziona

| File | Cosa fa |
|---|---|
| [dati.py](sicilia/dati.py) | Legge il database SQLite e assegna zona, lingua e tipo di struttura |
| [viaggi.py](sicilia/viaggi.py) | Ricostruisce i viaggi e conta giri, coppie di zone e itinerari |
| [analisi.py](sicilia/analisi.py) | Riduce le recensioni a totali, in [risultati](risultati/sicilia.json) |
| [testi.py](sicilia/testi.py) | Scrive le frasi della pagina e si ferma se una conclusione non è più vera |
| [dashboard.py](sicilia/dashboard.py) | Crea la pagina HTML dai totali e dai file in [web](web) |
| [controlli.py](sicilia/controlli.py) | Confronta i giri con le date rimescolate a caso |

## Provare il codice

Serve Python 3.11 o successivo. La pagina reale si ricrea dai totali inclusi:

```
pip install -r requirements.txt
python -m sicilia.dashboard
python -m pytest
```

Le recensioni non sono incluse, ma l'analisi si può provare dall'inizio con hotel, utenti e recensioni **inventati**:

```
python esempio/genera_dati.py
python -m sicilia.dashboard --esempio
```

Il risultato è in `esempio/dati/index.html`.

## Dati, diritti e privacy

- Le recensioni sono state raccolte da TripAdvisor a febbraio 2024. I termini del sito non permettono di raccoglierle in automatico né di ridistribuirle senza autorizzazione, quindi **qui non ci sono** né i dati né gli script di raccolta.
- Dei dati reali restano solo i totali per zona, le immagini e le tabelle di configurazione.
- Il progetto non ha alcun legame con TripAdvisor.

## Limiti

- Chi recensisce non rappresenta tutti i turisti, e chi recensisce un solo hotel del suo viaggio sembra fermo: le quote di giri sono stime per difetto.
- Il calo dei giri può dipendere da come si usa TripAdvisor, non solo da come si viaggia.
- La lingua della recensione non è la nazionalità: per brevità "italiani" sono quelli che scrivono in italiano.
- Due persone con lo stesso nome e la stessa provenienza verrebbero contate come una. Un siciliano che passa due fine settimana in zone diverse risulta in giro.
- I contorni della carta sono semplificati e le linee non seguono le strade.
- Appartamenti e case prenotati su altri siti non sono compresi.

## Licenza

Il codice è distribuito con [licenza MIT](LICENSE). La licenza non riguarda i dati di TripAdvisor.
