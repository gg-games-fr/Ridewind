#!/usr/bin/env python3
"""Ridewind : télécharge depuis OpenStreetMap (Overpass) les points d'eau, cimetières,
pizzerias et boulangeries, et les range en tuiles de 0,5° dans data/poi/.

Usage : python tools/build_poi.py [dossier_sortie] [sud,ouest,nord,est]
Variable d'environnement OVERPASS_URL : serveur unique (tests).
"""
import json, math, os, sys, time, urllib.request, urllib.parse, urllib.error, datetime

OUT = sys.argv[1] if len(sys.argv) > 1 else 'data/poi'
BBOX = sys.argv[2] if len(sys.argv) > 2 else '41.2,-5.3,51.2,9.7'   # France métropolitaine
S, W, N, E = [float(x) for x in BBOX.split(',')]
T = 0.5
MIRRORS = [os.environ['OVERPASS_URL']] if os.environ.get('OVERPASS_URL') else [
    'https://overpass-api.de/api/interpreter',
    'https://overpass.kumi.systems/api/interpreter',
    'https://overpass.private.coffee/api/interpreter',
]

def query(s, w, n, e):
    a = '(%s,%s,%s,%s)' % (s, w, n, e)
    return ('[out:json][timeout:180];(' +
        'node["amenity"="drinking_water"]["drinking_water"!="no"]' + a + ';' +
        'node["amenity"="water_point"]["drinking_water"="yes"]' + a + ';' +
        'node["amenity"="fountain"]["drinking_water"="yes"]' + a + ';' +
        'node["natural"="spring"]["drinking_water"="yes"]' + a + ';' +
        'node["man_made"="water_tap"]["drinking_water"!="no"]' + a + ';' +
        'node["man_made"="water_well"]["drinking_water"="yes"]' + a + ';' +
        'nwr["landuse"="cemetery"]' + a + ';' +
        'nwr["amenity"="grave_yard"]' + a + ';' +
        'nwr["amenity"~"^(restaurant|fast_food)$"]["cuisine"~"pizza"]' + a + ';' +
        'nwr["amenity"~"^(restaurant|fast_food)$"]["name"~"pizz",i]' + a + ';' +
        'nwr["shop"="bakery"]' + a + ';' +
        ');out center tags;')

def kind(t):
    """Code court du type de point (voir l'appli), ou None."""
    if t.get('landuse') == 'cemetery' or t.get('amenity') == 'grave_yard':
        return None if t.get('access') in ('private', 'no') else 'c'
    a = t.get('amenity')
    if a == 'drinking_water': return 'w'
    if a == 'water_point': return 'p'
    if a == 'fountain': return 'f'
    if t.get('natural') == 'spring': return 's'
    if t.get('man_made') == 'water_tap': return 't'
    if t.get('man_made') == 'water_well': return 'u'
    if t.get('shop') == 'bakery': return 'b'
    if a == 'restaurant': return 'z'
    if a == 'fast_food': return 'y'
    return None

def fetch(q):
    err = None
    for attempt in range(4):
        for u in MIRRORS:
            try:
                req = urllib.request.Request(u, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'ridewind-poi-builder (github pages app)'})
                with urllib.request.urlopen(req, timeout=240) as r:
                    j = json.load(r)
                if isinstance(j.get('elements'), list):
                    return j['elements']
                err = 'réponse inattendue'
            except Exception as ex:
                err = ex
        time.sleep(10 * (attempt + 1))
    raise RuntimeError(err)

def main():
    os.makedirs(OUT, exist_ok=True)
    meta_path = os.path.join(OUT, 'meta.json')
    tiles = {}
    iy0, iy1 = math.floor(S / T), math.ceil(N / T) - 1
    ix0, ix1 = math.floor(W / T), math.ceil(E / T) - 1
    cells = [(iy, ix) for iy in range(iy0, iy1 + 1) for ix in range(ix0, ix1 + 1)]
    failed = 0; total = 0
    for k, (iy, ix) in enumerate(cells, 1):
        cid = '%d_%d' % (iy, ix)
        s, w, n, e = iy * T, ix * T, (iy + 1) * T, (ix + 1) * T
        try:
            els = fetch(query(s, w, n, e))
        except Exception as ex:
            failed += 1
            print('[%d/%d] %s ÉCHEC : %s' % (k, len(cells), cid, ex), flush=True)
            continue
        seen, pts = set(), []
        for el in els:
            t = el.get('tags') or {}
            c = kind(t)
            lat = el.get('lat', (el.get('center') or {}).get('lat'))
            lon = el.get('lon', (el.get('center') or {}).get('lon'))
            if not c or lat is None or lon is None: continue
            if not (s <= lat < n and w <= lon < e): continue   # chaque point dans une seule tuile
            key = (el.get('type'), el.get('id'))
            if key in seen: continue
            seen.add(key)
            hours = (t.get('opening_hours') or '')[:90] if c in ('z', 'y', 'b') else ''
            pts.append([c, round(lat, 5), round(lon, 5), (t.get('name') or '')[:60], hours])
        pts.sort(key=lambda p: (p[1], p[2]))
        path = os.path.join(OUT, cid + '.json')
        if pts:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(pts, f, ensure_ascii=False, separators=(',', ':'))
        elif os.path.exists(path):
            os.remove(path)
        tiles[cid] = len(pts); total += len(pts)
        print('[%d/%d] %s : %d points' % (k, len(cells), cid, len(pts)), flush=True)
        time.sleep(1 if len(MIRRORS) > 1 else 0)
    # on garde les tuiles déjà connues hors de la zone demandée
    old = {}
    if os.path.exists(meta_path):
        try: old = json.load(open(meta_path, encoding='utf-8')).get('tiles', {})
        except Exception: old = {}
    for cid, cnt in old.items():
        if cid not in tiles and not any(cid == '%d_%d' % c for c in cells): tiles[cid] = cnt
    # une tuile en échec reste avec son ancienne valeur si elle existait
    for iy, ix in cells:
        cid = '%d_%d' % (iy, ix)
        if cid not in tiles and cid in old: tiles[cid] = old[cid]
    meta = {'generated': datetime.date.today().isoformat(), 'tile': T, 'tiles': tiles, 'count': sum(tiles.values())}
    with open(meta_path, 'w', encoding='utf-8') as f:
        json.dump(meta, f, separators=(',', ':'))
    print('Terminé : %d points, %d tuiles, %d échecs' % (meta['count'], len(tiles), failed))
    if failed > len(cells) * 0.3: sys.exit(1)

if __name__ == '__main__':
    main()
