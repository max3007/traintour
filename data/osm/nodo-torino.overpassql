/*
  Nodo di Torino: binari di linea tra Porta Susa e Settimo, compreso il
  passante sotterraneo (Porta Susa – Dora – Rebaudengo – Stura).
  Da incollare su https://overpass-turbo.eu, poi Esegui ed Esporta → GeoJSON.
  Salvare il risultato come data/osm/nodo-torino.geojson.

  Dati © OpenStreetMap contributors, licenza ODbL.
*/
[out:json][timeout:90];
way["railway"="rail"][!"service"](45.060,7.650,45.140,7.750);
out geom;
