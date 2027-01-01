const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
const MESI_INTERI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
  "novembre", "dicembre"];

// ---- Itinerari: le tappe sono in ordine geografico, perché della visita si conosce solo il mese. ----
function itinerari() {
  const lista = $("itinerari"), v = vista(), zona = stato.zona;
  lista.replaceChildren();
  const scelti = v.itinerari.filter(([tappe]) => zona === TUTTA || tappe.includes(zona)).slice(0, 8);
  $("nessuno").hidden = scelti.length > 0;
  for (const [tappe, n] of scelti) {
    const li = html("li", "", undefined, lista), strada = html("ol", "strada", undefined, li);
    for (const t of tappe) html("li", t === zona ? "scelta" : "", D.zone[t].nome, strada);
    html("span", "quanti", `${numero(n)} giri`, li);
  }
}

// ---- Quota di giri per anno ----
function andamento() {
  const g = $("andamento"), L = 720, H = 300, sin = 44, des = 128, alto = 14, basso = 30;
  const serie = [["italiano", "Italiano"], ["straniere", "Altre lingue"]];
  const primo = +Object.keys(D.anni)[0], anni = D.quote.italiano.length;
  const max = Math.ceil(Math.max(1, ...serie.flatMap(([k]) => D.quote[k].map((q) => q ?? 0))) / 5) * 5;
  const x = (i) => sin + (i * (L - sin - des)) / (anni - 1), y = (q) => H - basso - (q / max) * (H - alto - basso);
  for (let q = 0; q <= max; q += 5) {
    svg("line", { x1: sin, x2: L - des, y1: y(q), y2: y(q), class: q ? "griglia" : "asse" }, g);
    svg("text", { x: sin - 8, y: y(q) + 5, "text-anchor": "end" }, g, q + "%");
  }
  for (let i = 0; i < anni; i++) {
    svg("text", { x: x(i), y: H - 6, "text-anchor": "middle", class: i % 2 ? "alterno" : "" }, g, primo + i);
  }
  const guida = svg("line", { y1: alto, y2: H - basso, class: "guida", visibility: "hidden" }, g);
  for (const [k, nome] of serie) {
    const valori = D.quote[k].map((q, i) => (q === null ? null : [x(i), y(q)]));
    let d = "", penna = "M";
    for (const p of valori) { if (p) { d += penna + p.map((n) => n.toFixed(1)).join(" "); penna = "L"; } else penna = "M"; }
    svg("path", { d, class: "linea " + k }, g);
    valori.forEach((p) => p && svg("circle", { cx: p[0], cy: p[1], r: 4, class: "nodo " + k }, g));
    const ultimo = valori.findLast((p) => p);
    if (ultimo) svg("text", { x: ultimo[0] + 12, y: ultimo[1] + 5, class: "serie" }, g, nome);
  }
  const base = $("leggi-anno").textContent;
  const mostra = (e) => {
    const r = g.getBoundingClientRect(), i = Math.round((((e.clientX - r.left) * L) / r.width - sin) / (x(1) - x(0)));
    if (i < 0 || i >= anni) return;
    guida.setAttribute("x1", x(i)); guida.setAttribute("x2", x(i)); guida.setAttribute("visibility", "visible");
    $("leggi-anno").textContent = `${primo + i}: ` + serie.map(([k, nome]) =>
      `${nome.toLowerCase()} ${D.quote[k][i] === null ? "pochi giri" : D.quote[k][i].toLocaleString("it-IT") + "%"}`).join(", ");
  };
  g.addEventListener("pointermove", mostra);
  g.addEventListener("pointerdown", mostra);
  g.addEventListener("pointerleave", () => { guida.setAttribute("visibility", "hidden"); $("leggi-anno").textContent = base; });
}

// ---- Calendario: per ogni zona, come si distribuiscono i soggiorni nei dodici mesi ----
function calendario() {
  const lingua = +document.querySelector("input[name=calendario]:checked").value;
  const righe = D.zone.map((z) => {
    const serie = z.mesi[lingua], totale = serie.reduce((s, n) => s + (n ?? 0), 0);
    return { nome: z.nome, serie, totale, estate: totale ? ((serie[6] ?? 0) + (serie[7] ?? 0)) / totale : 0 };
  }).filter((r) => r.totale >= 100).sort((a, b) => b.estate - a.estate);
  const corpo = $("calendario").tBodies[0];
  corpo.replaceChildren();
  for (const r of righe) {
    const tr = html("tr", "", undefined, corpo);
    html("th", "", r.nome, tr).scope = "row";
    r.serie.forEach((n, m) => {
      const q = n === null ? null : (100 * n) / r.totale, td = html("td", "", q === null ? "" : Math.round(q), tr);
      const passo = q === null ? 0 : Math.min(6, Math.floor(q / 5));
      td.className = "p" + passo;
      td.title = `${r.nome}, ${MESI_INTERI[m]}: ` + (q === null ? "meno di 10 soggiorni" : `${q.toLocaleString("it-IT", { maximumFractionDigits: 1 })}%`);
    });
  }
}

// ---- Voti per tipo di struttura ----
function ospitalita() {
  const corpo = $("ospitalita").tBodies[0];
  for (const o of [...D.ospitalita].sort((a, b) => b.voto - a.voto)) {
    const tr = html("tr", "", undefined, corpo);
    html("th", "", o.forma, tr).scope = "row";
    html("td", "forte", o.voto.toLocaleString("it-IT", { minimumFractionDigits: 2 }), tr);
    for (const q of [o.voti[4], o.voti[0] + o.voti[1]]) {
      const td = html("td", "barra", undefined, tr);
      html("i", "", undefined, td).style.width = `calc((100% - 3.2em) * ${q / 100})`;
      html("span", "", Math.round(q) + "%", td);
    }
    html("td", "", numero(o.strutture), tr);
    html("td", "", numero(o.recensioni), tr);
  }
}

// ---- Tabella di tutte le coppie, alternativa testuale alla carta ----
$("coppie").addEventListener("toggle", (e) => { if (e.target.open) tabellaCoppie(); });
function tabellaCoppie() {
  const corpo = $("tabella-coppie").tBodies[0], z = stato.zona;
  corpo.replaceChildren();
  for (const [a, b, n] of vista().coppie.filter(([a, b]) => z === TUTTA || a === z || b === z).sort((p, q) => q[2] - p[2])) {
    const tr = html("tr", "", undefined, corpo);
    html("th", "", `${D.zone[a].nome} e ${D.zone[b].nome}`, tr).scope = "row";
    html("td", "", numero(n), tr);
  }
}

// ---- Avvio ----
D.zone.map((z, i) => [z.nome, i]).sort((a, b) => a[0].localeCompare(b[0], "it")).forEach(([nome, i]) => $("zona").add(new Option(nome, i)));
for (const id of ["lingua", "periodo", "zona"]) {
  $(id).addEventListener("change", (e) => {
    stato[id] = id === "zona" ? +e.target.value : e.target.value;
    aggiorna();
  });
}
$("indietro").addEventListener("click", () => { scegliZona(TUTTA); $("zona").focus(); });
document.querySelectorAll("input[name=calendario]").forEach((r) => r.addEventListener("change", calendario));
new ResizeObserver(([e]) => {
  const nuova = LARGHEZZA / Math.max(1, e.contentRect.width);
  if (Math.abs(nuova - unita) < 0.01) return;
  unita = nuova;
  disegnaTratte();
  disegnaPunti();
}).observe(carta);
unita = LARGHEZZA / Math.max(1, carta.getBoundingClientRect().width);
aggiorna();
andamento();
calendario();
ospitalita();
