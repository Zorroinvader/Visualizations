# Visualizations

Zeigt, wo Juans Daten liegen, wie sie zusammenhängen und wer damit arbeitet. Nur lesend.

```
python3 snapshot.py     # holt den aktuellen Stand von Mac, Windows, WSL und Gaia
open mockup/index.html
```

- **Wo liegt was:** Karte der Geräte mit allem, was darauf liegt, und ob die Kopien gleich sind. Ein Klick zeigt die Einträge, ein Eintrag zeigt seine Orte.
- **Wie hängt es zusammen:** Arten von Einträgen und ihre Beziehungen.
- **Wer fragt wen:** jede Anfrage Schritt für Schritt.

`mockup/db.js` und `mockup/live.js` enthalten echte Inhalte. Sie bleiben auf dem Mac und gehören nie ins Repo.

## Gut zu wissen
- In PostgreSQL liegen alle Inhalte in **einer** Tabelle `record`. Die Ansicht teilt sie nach `kind` auf.
- „Gleich wie Gaia“ vergleicht die Versionsnummer jedes Eintrags aus dem letzten Abgleich (`places.py`). Was danach auf dem Gerät geändert wurde, zählt erst beim nächsten Abgleich.
- Die Pfeile der Karte stehen im Programmcode und werden nicht gemessen.
