const D = JSON.parse(document.getElementById("dati").textContent);
const $ = (id) => document.getElementById(id);
const TUTTA = -1, TRATTE_INSIEME = 60, RIGHE_CARTELLO = 8, MINIMO_GIRI = 30;
const stato = { lingua: "tutte", periodo: "2012-2023", zona: TUTTA };
const numero = (n) => n.toLocaleString("it-IT", { useGrouping: "always" });
const vista = () => D.viste[stato.lingua][stato.periodo];
const movimentoRidotto = matchMedia("(prefers-reduced-motion: reduce)");

function svg(nome, attributi, padre, testo) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", nome);
  for (const [k, v] of Object.entries(attributi)) e.setAttribute(k, v);
  if (testo !== undefined) e.textContent = testo;
  padre?.append(e);
  return e;
}

function html(nome, classe, testo, padre) {
  const e = document.createElement(nome);
  if (classe) e.className = classe;
  if (testo !== undefined) e.textContent = testo;
  padre?.append(e);
  return e;
}

// ---- Proiezione: un grado di longitudine è accorciato quanto serve a questa latitudine. ----
const LARGHEZZA = 1000, OVEST = 11.75, NORD = 38.86, SCALA = 300, SCHIACCIA = Math.cos((37.6 * Math.PI) / 180);
const px = (lon, lat) => [(lon - OVEST) * SCHIACCIA * SCALA, (NORD - lat) * SCALA];
const LAMPEDUSA = [232, 640]; // starebbe 130 km più a sud: è disegnata in un riquadro
const punti = D.zone.map((z) => (z.latitudine < 36 ? LAMPEDUSA : px(z.longitudine, z.latitudine)));

const carta = $("carta");
const tracciato = (coste) => "M" + coste.map(([a, b]) => px(a, b).map((n) => n.toFixed(1)).join(" ")).join("L");
svg("path", { d: tracciato(CALABRIA) + "Z", class: "terra lontana" }, carta);
svg("path", { d: tracciato(SICILIA) + "Z", class: "terra" }, carta);
for (const [lon, lat, rx, ry, giro] of ISOLE) {
  const [x, y] = px(lon, lat);
  svg("ellipse", { cx: x, cy: y, rx: rx * SCHIACCIA * SCALA, ry: ry * SCALA, transform: `rotate(${giro} ${x} ${y})`, class: "terra" }, carta);
}
svg("rect", { x: 196, y: 606, width: 160, height: 66, rx: 6, class: "riquadro" }, carta);
svg("ellipse", { cx: LAMPEDUSA[0], cy: LAMPEDUSA[1], rx: 17, ry: 6, transform: `rotate(12 ${LAMPEDUSA})`, class: "terra" }, carta);
const stratoTratte = svg("g", { class: "tratte" }, carta);
const stratoPunti = svg("g", {}, carta);
const stratoNomi = svg("g", { class: "nomi" }, carta);
const cerchi = [], nomi = [];
D.zone.forEach((z, i) => {
  const [x, y] = punti[i];
  cerchi.push(svg("circle", { cx: x, cy: y, class: "punto" }, stratoPunti));
  nomi.push(svg("text", { class: "nome" }, stratoNomi, z.nome));
  // Il bersaglio è più grande del punto, così si tocca bene anche col dito.
  svg("circle", { cx: x, cy: y, r: 17, class: "bersaglio", "data-zona": i }, stratoPunti);
});
let unita = 1; // quante unità del disegno valgono un pixel dello schermo

// Una leggera curva separa le linee che altrimenti si coprirebbero lungo la costa.
function curva(a, b) {
  const [x1, y1] = punti[a], [x2, y2] = punti[b];
  const verso = ((x1 + x2) / 2 - 540) * (y2 - y1) - ((y1 + y2) / 2 - 355) * (x2 - x1) > 0 ? 1 : -1;
  const cx = (x1 + x2) / 2 - verso * (y2 - y1) * 0.13, cy = (y1 + y2) / 2 + verso * (x2 - x1) * 0.13;
  return `M${x1} ${y1}Q${cx.toFixed(1)} ${cy.toFixed(1)} ${x2} ${y2}`;
}

function disegnaTratte() {
  const v = vista(), tutte = stato.zona === TUTTA;
  let scelte = [...v.coppie].sort((p, q) => q[2] - p[2]);
  scelte = tutte ? scelte.slice(0, TRATTE_INSIEME) : scelte.filter(([a, b]) => a === stato.zona || b === stato.zona);
  const massimo = scelte[0]?.[2] ?? 1, spesse = tutte ? 11 : 13;
  stratoTratte.replaceChildren();
  for (const [a, b, n] of scelte.reverse()) {
    const g = svg("path", {
      d: curva(a, b), class: "tratta", "data-a": a, "data-b": b, "data-n": n,
      "stroke-width": (Math.max(0.7, (n / massimo) * spesse) * unita).toFixed(2),
      "stroke-opacity": (0.28 + 0.6 * (n / massimo)).toFixed(2),
    }, stratoTratte);
    if (!tutte && !movimentoRidotto.matches) {
      const lunga = g.getTotalLength(), dalPrimo = a === stato.zona;
      g.animate([{ strokeDasharray: `${lunga} ${lunga}`, strokeDashoffset: dalPrimo ? lunga : -lunga },
        { strokeDasharray: `${lunga} ${lunga}`, strokeDashoffset: 0 }], { duration: 450, easing: "ease-out" });
    }
  }
}

function disegnaPunti() {
  const v = vista(), legate = new Map();
  for (const [a, b, n] of v.coppie) {
    if (a === stato.zona) legate.set(b, n);
    if (b === stato.zona) legate.set(a, n);
  }
  const piccola = unita > 1.75;
  const evidenti = stato.zona === TUTTA ? v.zone.map((n, i) => [i, n]).sort((p, q) => q[1] - p[1]).map(([i]) => i)
    : [...legate].sort((p, q) => q[1] - p[1]).map(([i]) => i);
  const conNome = new Set([stato.zona, ...(piccola ? evidenti.slice(0, 5) : D.zone.keys())]);
  D.zone.forEach((z, i) => {
    const scelta = i === stato.zona, spenta = stato.zona !== TUTTA && !scelta && !legate.has(i);
    const r = (scelta ? 8 : 4.5) * unita, [x, y] = punti[i];
    cerchi[i].setAttribute("r", r);
    cerchi[i].setAttribute("class", "punto" + (scelta ? " scelto" : "") + (spenta ? " spento" : ""));
    const lato = z.etichetta, d = r + 4 * unita, corpo = 13 * unita, t = nomi[i];
    t.setAttribute("x", lato === "e" ? x + d : lato === "o" ? x - d : x);
    t.setAttribute("y", lato === "n" ? y - d : lato === "s" ? y + d + corpo * 0.8 : y + corpo * 0.34);
    t.setAttribute("text-anchor", lato === "e" ? "start" : lato === "o" ? "end" : "middle");
    t.setAttribute("font-size", corpo);
    t.setAttribute("stroke-width", 3.5 * unita);
    t.setAttribute("class", "nome" + (scelta ? " scelto" : "") + (spenta ? " spento" : ""));
    t.style.display = conNome.has(i) ? "" : "none";
    // Sugli schermi stretti un nome a destra può uscire dalla carta: allora sta sopra il punto, allineato al bordo.
    if (lato === "e" && conNome.has(i) && x + d + t.getComputedTextLength() > LARGHEZZA) {
      t.setAttribute("x", LARGHEZZA);
      t.setAttribute("y", y - d);
      t.setAttribute("text-anchor", "end");
    }
  });
}

// ---- Il cartello: dove altro dorme chi passa da qui. La freccia indica la direzione reale. ----
function rigaCartello(corpo, i, quota, da) {
  const tr = html("tr", "", undefined, corpo), nome = html("th", "", undefined, tr);
  nome.scope = "row";
  if (da !== undefined) {
    const z = D.zone[da], w = D.zone[i];
    const angolo = (Math.atan2((w.longitudine - z.longitudine) * SCHIACCIA, w.latitudine - z.latitudine) * 180) / Math.PI;
    const freccia = svg("svg", { viewBox: "0 0 20 20", class: "freccia", "aria-hidden": "true" }, nome);
    svg("path", { d: "M10 18V4M4 10l6-7 6 7", transform: `rotate(${angolo.toFixed(0)} 10 10)` }, freccia);
  }
  const b = html("button", "", D.zone[i].nome, nome);
  b.type = "button";
  // Il pulsante scompare con le vecchie righe: chi usa la tastiera riparte dal titolo del nuovo cartello.
  b.addEventListener("click", () => { scegliZona(i); $("localita").focus(); });
  html("td", "", `${quota}%`, tr);
}

function cartello() {
  const v = vista(), tutte = stato.zona === TUTTA, corpo = $("righe");
  corpo.replaceChildren();
  $("localita").textContent = tutte ? "Sicilia" : D.zone[stato.zona].nome;
  $("indietro").hidden = tutte;
  const giri = tutte ? v.giri : v.zone[stato.zona];
  let righe = tutte ? v.zone.map((n, i) => [i, n]) : v.coppie.filter(([a, b]) => a === stato.zona || b === stato.zona)
    .map(([a, b, n]) => [a === stato.zona ? b : a, n]);
  righe = righe.filter(([, n]) => n).sort((p, q) => q[1] - p[1]).slice(0, RIGHE_CARTELLO);
  if (giri < MINIMO_GIRI || !righe.length) {
    $("spiega").textContent = "Con queste scelte i giri sono troppo pochi per dirlo. Prova ad allargare gli anni o la lingua.";
    $("base").textContent = "";
    return;
  }
  $("spiega").textContent = tutte ? "Su 100 giri dell'isola, quanti fanno tappa in ogni zona"
    : "Su 100 giri che passano di qui, quanti dormono anche in queste zone";
  for (const [i, n] of righe) rigaCartello(corpo, i, Math.round((100 * n) / giri), tutte ? undefined : stato.zona);
  $("base").textContent = `Calcolato su ${numero(giri)} giri.`;
}

function riassunto() {
  const v = vista();
  $("riassunto").textContent = v.giri < MINIMO_GIRI
    ? "Con queste scelte ci sono troppo pochi giri."
    : `${numero(v.giri)} giri su ${numero(v.viaggi)} viaggi: il ${v.quota.toLocaleString("it-IT")}%.`;
  $("mostrate").textContent = stato.zona === TUTTA
    ? `Più la linea è spessa, più persone hanno dormito in entrambe le zone. Sono disegnate le ${Math.min(TRATTE_INSIEME, v.coppie.length)} tratte più frequenti.`
    : `Più la linea è spessa, più persone hanno dormito anche nell'altra zona. Le coppie con meno di 10 persone non compaiono.`;
}

function aggiorna() {
  disegnaTratte();
  disegnaPunti();
  cartello();
  riassunto();
  itinerari();
  if ($("coppie").open) tabellaCoppie();
}

function scegliZona(i) {
  stato.zona = i;
  $("zona").value = i;
  aggiorna();
}

// ---- Etichetta che segue il puntatore ----
const nota = $("nota");
function mostraNota(evento) {
  const z = evento.target.dataset?.zona, t = evento.target.closest?.(".tratta");
  if (z === undefined && !t) { nota.hidden = true; return; }
  const v = vista();
  nota.textContent = z !== undefined
    ? `${D.zone[z].nome}: ${v.zone[z] ? numero(v.zone[z]) + " giri" : "meno di 10 giri"}`
    : `${D.zone[t.dataset.a].nome} e ${D.zone[t.dataset.b].nome}: ${numero(+t.dataset.n)} giri`;
  nota.hidden = false;
  const riquadro = $("tavola").getBoundingClientRect(), largo = nota.offsetWidth;
  const x = evento.clientX - riquadro.left, y = evento.clientY - riquadro.top;
  nota.style.left = Math.max(4, Math.min(x + 14, riquadro.width - largo - 4)) + "px";
  nota.style.top = (y > 50 ? y - 40 : y + 22) + "px";
}
carta.addEventListener("pointermove", mostraNota);
carta.addEventListener("pointerleave", () => { nota.hidden = true; });
carta.addEventListener("click", (e) => {
  const z = e.target.dataset?.zona;
  if (z !== undefined) scegliZona(+z === stato.zona ? TUTTA : +z);
});
