# Visualizations

Datenbank-Verwaltung für Gaia, nur lesend: Tabellen, Schema und Gespräche zwischen den Systemen.

```
python3 snapshot.py     # holt den aktuellen Stand, liest nur
open mockup/index.html
```

- **Tabellen:** alle Einträge, sortierbar und durchsuchbar. Eine Zeile zeigt ihre Felder, verknüpfte Einträge, wer sie geschrieben hat und bei welcher Suche sie freigegeben wurde.
- **Schema:** wie die Tabellen zusammenhängen und wer schreibt oder liest.
- **Gespräche:** jede Anfrage Schritt für Schritt.

`mockup/db.js` und `mockup/live.js` enthalten echte Inhalte. Sie bleiben auf dem Mac und gehören nie ins Repo.

## Gut zu wissen
- In PostgreSQL liegen alle Inhalte in **einer** Tabelle `record`. Die Ansicht teilt sie nach `kind` auf.
- Ein echter Fremdschlüssel besteht nur vom Suchindex (`chunk`) zu `record`. Alle anderen Verbindungen kennt nur das Programm.
- Wer liest, steht im Programmcode und wird nicht gemessen.
