# Alta Velocità italiana in 3D: riepilogo di progetto

Riepilogo della sessione di definizione e verifica di fattibilità, svolta in una chat di claude.ai.
Non c'è ancora codice; per i dati sono decise solo le fonti, senza uno schema formale.

## Obiettivo

Una pagina web interattiva in 3D sull'Alta Velocità italiana che unisce architettura e ingegneria. Ha due modalità:

- **Visita guidata cinematografica** lungo la dorsale Torino–Salerno: il treno è una scia di luce sul tracciato reale, con soste alle stazioni d'autore e alle grandi opere.
- **Esplorazione libera**: si tocca una stazione o un'opera e si apre la sua scheda.

I livelli sono due: sopra l'architettura delle stazioni, sotto l'ingegneria di gallerie, cavità sotterranee e ponti.

## Decisioni prese

1. **Mapbox abbandonato**: i suoi edifici 3D sono volumi generici e non mostrano l'architettura reale.
2. **CesiumJS con Google Photorealistic 3D Tiles abbandonato**: per i progetti Google con fatturazione nello Spazio economico europeo creati dopo l'8 luglio 2025 le Photorealistic 3D Tiles non sono disponibili.
3. **Tecnologia scelta**: le mappe 3D della Maps JavaScript API (`Map3DElement`), con gli stessi modelli fotografici. Si usano:
   - `flyCameraTo` e `flyCameraAround` per il volo e le soste;
   - `Polyline3DElement` con `drawsOccludedSegments` per vedere le gallerie attraverso la montagna;
   - modelli glTF propri per le cavità sotterranee.
4. **Rinuncia**: la camera non scende sottoterra. Al suo posto ci sono volumi semitrasparenti visti dall'alto e un pannello con il profilo in sezione.
5. **Video**: per la Map Tiles API i video promozionali non possono superare i 30 secondi. Va verificato se lo stesso limite vale per le mappe 3D.
6. **Tono**: le soste al binario 21 di Milano e alla strage di Bologna sono sobrie, senza effetti, musica o scia.
7. **Peso sull'ingegneria e ramo Napoli–Bari**: il racconto dà più spazio all'ingegneria (gallerie, cavità, ponti e viadotti) che all'architettura. Il progetto comprende anche il ramo Napoli–Bari, che parte da Afragola: una linea in costruzione, da raccontare attraverso le sue opere.
8. **Scopo**: solo divulgativo e culturale. Niente candidature, proposte ad aziende o portfolio.
9. **Lingue**: italiano e inglese. Tutti i testi (nomi, sintesi, schede, interfaccia) esistono in entrambe le lingue.

## Dati

- **Tracciati**: OpenStreetMap, con `railway=rail`, `usage=main`, `highspeed=yes` e `tunnel=yes` / `bridge=yes` per gallerie e ponti. Si esporta in GeoJSON da overpass-turbo.eu. Va citato OpenStreetMap secondo la licenza ODbL. La query è in `data/osm/dorsale-av.overpassql`; il risultato va salvato come `data/osm/dorsale-av.geojson`.
- **Volumi sotterranei**: modelli glTF costruiti a mano dalle misure pubblicate, mai ricalcati dal 3D di Google.
- **Schede**: testi in HTML, uno per lingua (`schede/it/`, `schede/en/`), ciascuno da verificare prima della pubblicazione.
- **Soste**: `data/soste.json`, validato da `data/soste.schema.json`. Ogni sosta ha nome e sintesi bilingui, livelli (sopra/sotto), tono (normale/sobrio), posizione, parametri della camera, eventuali volumi sotterranei, fonti e stato di verifica. Coordinate e camera sono per ora indicative.

## Soste e contenuti delle schede

1. **Torino Porta Susa**: AREP con d'Ascia e Magnaghi, 2013. Galleria in acciaio e vetro lunga circa 385 m, come un Frecciarossa.
   *Inquadratura*: la scia del treno la attraversa tutta.
2. **Milano Centrale**: Ulisse Stacchini, concorso del 1912, inaugurazione nel 1931. Memoria: il binario 21, da cui partirono le deportazioni del 1943-44.
   *Inquadratura*: discesa dalla facciata verso il binario 21.
3. **Ponte sul Po (Piacenza)**: ponte strallato di circa 400 m, raggiunto dal viadotto Piacenza lungo oltre 5 km.
   *Inquadratura*: passaggio radente sugli stralli.
4. **Reggio Emilia Mediopadana**: Santiago Calatrava, 2013. Unica fermata AV tra Milano e Bologna, accanto all'A1.
   *Inquadratura*: la camera segue le onde della copertura.
5. **Bologna Centrale**: in superficie l'orologio fermo alle 10:25 del 2 agosto 1980; sotto, la stazione AV, una cavità di circa 640 × 56 m profonda 23 m, di Isozaki e Maffei con Arup.
   *Inquadratura*: ferma sull'orologio, poi la cavità in trasparenza.
6. **Bologna–Firenze**: su 78,5 km, 73,8 sono in galleria. Vaglia circa 18,7 km, Firenzuola circa 15,3 km, fino a 600-700 m di roccia sopra.
   *Inquadratura*: profilo in sezione della montagna e scia vista attraverso la roccia.
7. **Firenze Santa Maria Novella e Belfiore**: SMN è del Gruppo Toscano guidato da Michelucci, concorso del 1932. Belfiore è di Foster e Arup, profonda circa 25 m, con il passante formato da due gallerie di circa 5 km; fine lavori prevista entro il 2029.
   *Inquadratura*: SMN in superficie, Belfiore come cantiere aperto.
8. **Roma Termini**: Angiolo Mazzoni; il "Dinosauro" di Montuori e Vitellozzi, del 1950, che segue le mura serviane.
   *Inquadratura*: la camera scorre lungo la pensilina fino alle mura.
9. **Napoli Afragola**: Zaha Hadid Architects, aperta nel 2017, un anno dopo la morte di Hadid; la hall è un ponte sopra i binari.
   *Inquadratura*: volo radente sopra la hall.

## Cosa resta da fare

- [x] 1. Chiarire lo scopo del progetto. → Solo divulgativo e culturale.
- [ ] 2. Confermare le soste ed eventualmente aggiungere Tiburtina, Napoli Centrale o Salerno.
- [ ] 2b. Definire le soste del ramo Napoli–Bari (opere, gallerie e stato dei lavori), estendere la query Overpass a questo ramo e verificare come è mappato su OpenStreetMap, dato che è ancora in costruzione.
- [ ] 3. Controllare la qualità del 3D su Google Earth ad Afragola, alla Mediopadana e sul ponte sul Po.
- [ ] 4. Creare il progetto Google Cloud con la fatturazione, attivare la Maps JavaScript API, impostare un tetto di spesa e verificare il prezzo delle mappe 3D.
- [ ] 5. Verificare che le mappe 3D funzionino con un account italiano, e il limite sui video.
- [x] 6. Scrivere la query Overpass ed esportare la dorsale in GeoJSON. → Fatto con la versione 2 della query. Dati grezzi in `data/osm/dorsale-av.geojson`; dorsale unica Torino–Salerno in `data/osm/dorsale.geojson` (983 km: 228 in galleria, 153 su ponti e viadotti), ricavata con `tools/estrai_tratta.py`. Restano 6,9 km di raccordi stimati in linea retta, quasi tutti nei nodi di Torino (passante Porta Susa–Stura, 3,8 km) e Milano (intorno a Centrale), da sostituire con il tracciato vero.
- [x] 6b. Anteprima 2D della dorsale per controllare il tracciato: `anteprima/` (dati rigenerati con `node tools/prepara_anteprima.mjs`), pubblicata come artifact privato «Dorsale AV: anteprima».
- [x] 7. Definire lo schema dei dati di soste e schede.
- [ ] 8. Costruire il prototipo minimo, cioè la sola tratta Bologna–Firenze, e provarlo anche sul telefono.
- [x] 9. Decidere la lingua, solo italiano oppure anche inglese. → Italiano e inglese; serve anche un selettore di lingua nell'interfaccia.
- [ ] 10. Progettare l'usabilità: pausa, salto alla sosta successiva, barra di avanzamento, schede che salgono dal basso sul telefono, modalità leggera, versione con movimento ridotto, descrizione testuale per i lettori di schermo.
