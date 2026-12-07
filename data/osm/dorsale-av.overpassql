/*
  Dorsale Alta Velocità Torino–Salerno: binari AV con gallerie e ponti.
  Versione 3 (Torino: riquadro al posto della linea).

  Da incollare su https://overpass-turbo.eu, poi Esegui ed Esporta → GeoJSON.
  Salvare il risultato come data/osm/dorsale-av.geojson.

  Rispetto alla versione 1, che usava un corridoio di 6 km e lasciava buchi:
  A. prende tutti i binari AV d'Italia, senza corridoio;
  B. aggiunge i binari di linea (non di servizio) nei nodi di Torino,
     Milano, Firenze e Roma, dove i treni AV passano su binari non
     marcati come AV;
  C. aggiunge i binari di linea nei quattro buchi trovati nella versione 1
     (Santhià–Novara, Parma, uscita da Roma, Frosinone), nel caso siano
     tratti non marcati come AV;
  D. il passante AV di Firenze (Belfiore), ancora in costruzione.

  Il risultato contiene più del necessario (altre linee AV, binari di
  stazione): il tracciato unico si ricava poi con tools/estrai_tratta.py.

  Dati © OpenStreetMap contributors, licenza ODbL:
  https://www.openstreetmap.org/copyright
*/
[out:json][timeout:300];

area["ISO3166-1"="IT"][admin_level=2]->.italia;

/* A. Tutti i binari AV d'Italia */
way["railway"="rail"]["highspeed"="yes"](area.italia)->.av;

/* B. Nodi urbani */
/* Torino: un riquadro invece di una linea, che nella versione 2
   passava a est del passante e lo mancava */
way["railway"="rail"][!"service"](45.060,7.650,45.140,7.750)->.torino;
way["railway"="rail"][!"service"]
  (around:400,
    45.5234,9.0818, 45.5130,9.1100, 45.5050,9.1350, 45.4950,9.1750,
    45.4862,9.2047, 45.4840,9.2360, 45.4600,9.2400, 45.4321,9.2399)->.milano;
way["railway"="rail"][!"service"]
  (around:400,
    43.8116,11.2292, 43.7767,11.2477, 43.7850,11.2620, 43.7770,11.2800,
    43.7720,11.3000, 43.7700,11.3200)->.firenze;
way["railway"="rail"][!"service"]
  (around:400,
    41.9879,12.5125, 41.9430,12.5105, 41.9250,12.5200, 41.9100,12.5310,
    41.9009,12.5015, 41.8950,12.5250, 41.8991,12.5543)->.roma;

/* C. Buchi della versione 1 */
way["railway"="rail"][!"service"]
  (around:3000, 45.4185,8.1813, 45.4620,8.3980)->.santhia;
way["railway"="rail"][!"service"]
  (around:2000, 44.8534,10.2846, 44.8275,10.3818)->.parma;
way["railway"="rail"][!"service"]
  (around:2000, 41.9192,12.6688, 41.9016,12.7343)->.romaest;
way["railway"="rail"][!"service"]
  (around:3000, 41.5849,13.2869, 41.5203,13.4344)->.frosinone;

/* D. Passante AV di Firenze, in costruzione */
way["railway"="construction"]["construction"="rail"]
  (around:3000, 43.786,11.242, 43.776,11.300)->.cantieri;

(.av; .torino; .milano; .firenze; .roma; .santhia; .parma; .romaest; .frosinone; .cantieri;);
out geom;
