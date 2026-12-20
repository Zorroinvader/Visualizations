# Visualizations

Zeigt, wie IRIS, Gaia, die lokale KI und Theia miteinander reden: wer wen über welchen Endpunkt gefragt hat,
was zurückkam und was die lokale KI freigegeben hat.

```
python3 snapshot.py     # holt den aktuellen Stand, liest nur
open mockup/index.html
```

`mockup/live.js` enthält echte Fragen und Titel. Die Datei bleibt auf dem Mac und gehört nie ins Repo.

## Was gemessen ist und was nicht
- **Aus Gaias Protokollen:** Gerät, Endpunkt, Zeit, Frage, freigegebene und gespeicherte Einträge, Dauer.
- **Aus dem Programmcode:** die Reihenfolge der Schritte dazwischen. Ändert sich Gaia, muss die Ansicht mit.
- **Fehlt:** welche Einträge die KI bei einer Suche abgelehnt hat, welche Einträge ein Gerät bekam,
  leere Abgleiche und was IRIS nur auf dem Gerät tut.
