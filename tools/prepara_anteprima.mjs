// Prepara i dati dell'anteprima 2D: anteprima/italia.json e anteprima/dorsale.json.
// Uso: node tools/prepara_anteprima.mjs CARTELLA_CON_node_modules
//   (serve world-atlas@2.0.2 e topojson-client@3.1.0 installati lì)
// Contorni: Natural Earth via world-atlas (pubblico dominio).
// Dorsale: data/osm/dorsale.geojson, © OpenStreetMap contributors, ODbL.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const mods = path.resolve(process.argv[2] || '.');
const req = createRequire(path.join(mods, 'node_modules', 'x.js'));
const topo = req('topojson-client');
const world = JSON.parse(fs.readFileSync(req.resolve('world-atlas/countries-10m.json')));

const r4 = (x) => Math.round(x * 1e4) / 1e4;
const r5 = (x) => Math.round(x * 1e5) / 1e5;

// Douglas–Peucker su [lon,lat], tolleranza in gradi
function dp(pts, tol) {
  if (pts.length < 3) return pts;
  const keep = new Uint8Array(pts.length); keep[0] = keep[pts.length - 1] = 1;
  const stack = [[0, pts.length - 1]];
  while (stack.length) {
    const [a, b] = stack.pop();
    const [x1, y1] = pts[a], [x2, y2] = pts[b];
    const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1e-12;
    let m = -1, md = 0;
    for (let i = a + 1; i < b; i++) {
      const d = Math.abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / L;
      if (d > md) { md = d; m = i; }
    }
    if (md > tol) { keep[m] = 1; stack.push([a, m], [m, b]); }
  }
  return pts.filter((_, i) => keep[i]);
}

// Italia (380) più i paesi confinanti, per dare contesto
const vicini = { '380': 'Italia', '250': 'Francia', '756': 'Svizzera', '040': 'Austria', '705': 'Slovenia', '674': 'San Marino', '336': 'Vaticano' };
const paesi = topo.feature(world, world.objects.countries).features
  .filter((f) => vicini[f.id])
  .map((f) => {
    const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    const anelli = [];
    for (const p of polys) for (const ring of p) {
      // anello chiuso: si semplificano le due metà separatamente
      const h = Math.floor(ring.length / 2);
      const s = [...dp(ring.slice(0, h + 1), 0.005).slice(0, -1), ...dp(ring.slice(h), 0.005)]
        .map(([x, y]) => [r4(y), r4(x)]);
      const dentro = s.some(([la, lo]) => la > 35 && la < 48.5 && lo > 4 && lo < 20);
      if (s.length >= 4 && dentro) anelli.push(s);
    }
    return { id: f.id, nome: vicini[f.id], anelli };
  });
fs.writeFileSync('anteprima/italia.json', JSON.stringify(paesi));

const codici = { superficie: 's', galleria: 'g', ponte: 'p', raccordo_stimato: 'r' };
const d = JSON.parse(fs.readFileSync('data/osm/dorsale.geojson'));
const seg = d.features.map((f) => ({
  t: codici[f.properties.tipo],
  n: f.properties.nome || '',
  tr: f.properties.tratta,
  l: f.properties.lunghezza_m,
  c: dp(f.geometry.coordinates, 0.00004).map(([x, y]) => [r5(y), r5(x)]),
}));
fs.writeFileSync('anteprima/dorsale.json', JSON.stringify({ attribuzione: d.attribution, segmenti: seg }));

const soste = JSON.parse(fs.readFileSync('data/soste.json')).soste.map((s) => ({
  id: s.id, ordine: s.ordine, tipo: s.tipo, nome: s.nome, tono: s.tono,
  lat: s.posizione.lat, lng: s.posizione.lng, nota: s.verifica.note || '',
}));
fs.writeFileSync('anteprima/soste.json', JSON.stringify(soste));
for (const f of ['italia.json', 'dorsale.json', 'soste.json']) console.log(f, fs.statSync('anteprima/' + f).size, 'byte');
