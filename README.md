# Visualizations

Zeigt IRIS, Gaia und Theia als Baum. Man geht in ein System hinein und sieht, was es gerade macht, was es
zuletzt gemacht hat und ob alles beim nächsten angekommen ist.

Stand: Mockup mit erfundenen Beispieldaten, `mockup/index.html` im Browser öffnen.

## Woher die Daten kommen sollen
- **Gaia:** Datenbank, `access_log` (Anfragen der Geräte) und `run_log` (eigene Schritte). Es fehlt ein Zugang, der nur lesen darf.
- **IRIS auf den Geräten:** merkt sich heute nur den letzten Abgleich und Fehler. Es fehlt ein Verlauf, der mit an Gaia geht.
- **Theia:** meldet noch nicht zurück, was angekommen ist. Gaia weiß nur, was abgeholt wurde.

Dieses Repo enthält nur die Ansicht. Keine Chat-Inhalte und keine Zugangsdaten hier ablegen.
