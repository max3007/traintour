/*
  Dorsale Alta Velocità Torino–Salerno: binari AV con gallerie e ponti.
  Da incollare su https://overpass-turbo.eu, poi Esegui ed Esporta → GeoJSON.
  Salvare il risultato come data/osm/dorsale-av.geojson.

  Come funziona: prende i binari con highspeed=yes entro 6 km da una linea
  spezzata che segue la dorsale (around con più coppie lat,lon).
  I punti della spezzata sono approssimati: controllare sulla mappa che
  non manchino tratti e che non entrino rami di altre linee vicino ai nodi
  (Milano, Bologna, Firenze, Roma, Napoli). I rami in eccesso si tolgono
  dopo, in fase di pulizia del GeoJSON.

  Dati © OpenStreetMap contributors, licenza ODbL:
  https://www.openstreetmap.org/copyright
*/
[out:json][timeout:180];

way["railway"="rail"]["highspeed"="yes"]
  (around:6000,
    45.072,7.666,  45.140,7.780,  45.200,7.930,  45.360,8.170,   /* Torino → Santhià */
    45.450,8.620,  45.460,8.880,  45.520,9.060,  45.500,9.130,   /* Novara → Milano Certosa */
    45.486,9.205,  45.433,9.239,  45.360,9.330,  45.300,9.520,   /* Milano C.le → Lodi */
    45.070,9.730,  44.930,9.920,  44.860,10.070, 44.780,10.330,  /* Piacenza (Po) → Parma */
    44.724,10.650, 44.630,10.930, 44.530,11.230, 44.506,11.343,  /* Mediopadana → Bologna */
    44.460,11.360, 44.370,11.330, 44.220,11.330, 44.120,11.380,  /* Appennino: Pianoro → Firenzuola */
    43.980,11.320, 43.830,11.230, 43.776,11.248, 43.770,11.320,  /* Vaglia → Firenze */
    43.660,11.450, 43.530,11.570, 43.460,11.870, 43.340,11.920,  /* Direttissima → Arezzo */
    43.020,11.950, 42.720,12.110, 42.460,12.390, 42.250,12.550,  /* Chiusi → Orte → Sabina */
    42.000,12.550, 41.910,12.531, 41.901,12.502, 41.890,12.560,  /* Settebagni → Roma */
    41.800,12.900, 41.710,13.130, 41.620,13.360, 41.530,13.550,  /* Roma → Frosinone */
    41.470,13.850, 41.250,14.070, 41.040,14.310, 40.940,14.320,  /* Cassino → Afragola */
    40.853,14.272, 40.830,14.500, 40.800,14.620, 40.740,14.640,  /* Napoli → Nocera */
    40.675,14.772                                                /* Salerno */
  )->.av;

/* Passante AV di Firenze (Belfiore), ancora in costruzione */
way["railway"="construction"]["construction"="rail"]
  (around:3000, 43.786,11.242, 43.776,11.300)->.cantieri;

(.av; .cantieri;);
out geom;
