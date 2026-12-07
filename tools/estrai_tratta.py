"""Estrae dal GeoJSON di overpass-turbo un unico tracciato tra due punti.

Il GeoJSON OSM ha i due binari mappati separatamente e molti raccordi.
Qui si costruisce il grafo dei binari, si cerca il percorso più breve
tra i nodi più vicini ai due punti dati (penalizzando i binari non AV)
e si scrive una FeatureCollection di segmenti consecutivi, ciascuno con
tipo (superficie / galleria / ponte / raccordo_stimato), nome e lunghezza.

Nei nodi urbani la query non scarica gli scambi (binari con service=*),
quindi restano piccoli salti fra binari vicini. Il programma li supera con
collegamenti in linea retta, molto penalizzati:
  - fra vertici a meno di --salto-corto metri (default 60);
  - da un capolinea morto al vertice più vicino di un altro pezzo di rete,
    fino a --salto-lungo metri (default 5000).
Questi tratti escono come tipo "raccordo_stimato" e vanno sostituiti con
il tracciato vero quando i dati lo permettono.

Uso:
  python3 tools/estrai_tratta.py INGRESSO.geojson USCITA.geojson \
      --da LAT,LON --a LAT,LON [--nome "Bologna–Firenze"] [--aggiungi ALTRO.geojson ...]

Dati © OpenStreetMap contributors, ODbL.
"""
import argparse, heapq, json, math, collections


def hav(a, b):
    r = 6371008.8
    la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def tipo(p):
    if p.get('_stimato'):
        return 'raccordo_stimato'
    if p.get('tunnel') not in (None, 'no'):
        return 'galleria'
    if p.get('bridge') not in (None, 'no'):
        return 'ponte'
    return 'superficie'


def nome(p):
    return p.get('tunnel:name') or p.get('bridge:name') or p.get('name') or ''


STIMATO = {'_stimato': True}


def griglia(punti, cella):
    g = collections.defaultdict(list)
    for v in punti:
        g[(int(v[0] / cella), int(v[1] / cella))].append(v)
    return g


def vicini(g, v, cella, r=1):
    cx, cy = int(v[0] / cella), int(v[1] / cella)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            yield from g.get((cx + dx, cy + dy), ())


def collega(adj, a, b, d, peso):
    adj[a].append((b, d * peso, STIMATO))
    adj[b].append((a, d * peso, STIMATO))


def componenti(adj):
    comp = {}
    for v in adj:
        if v in comp:
            continue
        comp[v] = v; pila = [v]
        while pila:
            u = pila.pop()
            for w, _, _ in adj[u]:
                if w not in comp:
                    comp[w] = v; pila.append(w)
    return comp


def aggiungi_salti(adj, corto, lungo):
    # salti corti: vertici vicinissimi di binari diversi (scambi mancanti)
    cella = corto / 111000 * 1.5
    g = griglia(list(adj), cella)
    for v in list(adj):
        gia = {w for w, _, _ in adj[v]}
        for w in vicini(g, v, cella):
            if w != v and w not in gia and w > v:
                d = hav(v, w)
                if d <= corto:
                    collega(adj, v, w, d, 20.0)
    # salti lunghi: da ogni capolinea morto al pezzo di rete più vicino
    comp = componenti(adj)
    cella = lungo / 111000
    g = griglia(list(adj), cella)
    for v in [v for v, e in adj.items() if sum(1 for _, _, q in e if q is not STIMATO) == 1]:
        migliore = None
        for w in vicini(g, v, cella):
            if comp[w] != comp[v]:
                d = hav(v, w)
                if d <= lungo and (migliore is None or d < migliore[0]):
                    migliore = (d, w)
        if migliore:
            collega(adj, v, migliore[1], migliore[0], 50.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ingresso'); ap.add_argument('uscita')
    ap.add_argument('--da', required=True); ap.add_argument('--a', required=True)
    ap.add_argument('--nome', default='')
    ap.add_argument('--aggiungi', action='append', default=[], help='altri GeoJSON da unire al primo')
    ap.add_argument('--penalita-non-av', type=float, default=5.0)
    ap.add_argument('--salto-corto', type=float, default=60.0)
    ap.add_argument('--salto-lungo', type=float, default=5000.0)
    o = ap.parse_args()

    fs = json.load(open(o.ingresso))['features']
    for extra in o.aggiungi:
        fs += json.load(open(extra))['features']
    k = lambda p: (round(p[0], 7), round(p[1], 7))
    adj = collections.defaultdict(list)
    for f in fs:
        g = f['geometry']
        if g['type'] != 'LineString':
            continue
        p = f['properties']
        pen = 1.0 if p.get('highspeed') == 'yes' or p.get('railway') == 'construction' else o.penalita_non_av
        c = g['coordinates']
        for a, b in zip(c, c[1:]):
            d = hav(a, b)
            adj[k(a)].append((k(b), d * pen, p))
            adj[k(b)].append((k(a), d * pen, p))

    aggiungi_salti(adj, o.salto_corto, o.salto_lungo)

    def vicino(s):
        lat, lon = map(float, s.split(','))
        q = (lon, lat)
        n = min(adj, key=lambda v: hav(v, q))
        return n, hav(n, q)

    src, ds = vicino(o.da)
    dst, dd = vicino(o.a)
    dist = {src: 0.0}; prev = {}; pq = [(0.0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == dst:
            break
        if d > dist[u]:
            continue
        for v, w, p in adj[u]:
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd; prev[v] = (u, p); heapq.heappush(pq, (nd, v))
    if dst not in prev:
        raise SystemExit('Nessun percorso: la linea è interrotta tra i due punti.')

    passi = []
    v = dst
    while v != src:
        u, p = prev[v]; passi.append((u, v, p)); v = u
    passi.reverse()

    segmenti = []
    for u, v, p in passi:
        t, n = tipo(p), nome(p)
        if segmenti and segmenti[-1]['t'] == t and segmenti[-1]['n'] == n:
            segmenti[-1]['c'].append(v)
        else:
            segmenti.append({'t': t, 'n': n, 'c': [u, v], 'id': p.get('@id')})

    feats, km = [], collections.Counter()
    for s in segmenti:
        l = sum(hav(a, b) for a, b in zip(s['c'], s['c'][1:]))
        km[s['t']] += l
        feats.append({'type': 'Feature', 'properties': {'tipo': s['t'], 'nome': s['n'], 'lunghezza_m': round(l), 'osm': s['id']},
                      'geometry': {'type': 'LineString', 'coordinates': [list(c) for c in s['c']]}})
    tot = sum(km.values())
    json.dump({'type': 'FeatureCollection', 'name': o.nome,
               'attribution': 'Dati © OpenStreetMap contributors, ODbL — https://www.openstreetmap.org/copyright',
               'features': feats}, open(o.uscita, 'w'), ensure_ascii=False)
    print(f'aggancio: partenza a {ds:.0f} m, arrivo a {dd:.0f} m dal punto dato')
    print(f'totale {tot/1000:.1f} km in {len(feats)} segmenti; ' +
          ', '.join(f'{t} {v/1000:.1f} km' for t, v in km.most_common()))


if __name__ == '__main__':
    main()
