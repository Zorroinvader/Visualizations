# Visualizations

Zeigt, was in Gaia gerade passiert: die ganze Pipeline als Baum, jeden Schritt im Detail und den Weg
jedes Eintrags vom Chat bis zum Ergebnis.

Stand: Mockup mit Beispieldaten, `mockup/index.html` im Browser öffnen.

## Aufteilung
- **Gaia** (Repo `IRIS`, `src/gaia`) schreibt das Protokoll `run_log` und wird die Daten nur lesend ausliefern.
- **Dieses Repo** enthält nur die Ansicht. Keine Chat-Inhalte und keine Zugangsdaten hier ablegen.
