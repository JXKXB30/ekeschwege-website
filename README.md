# Evangelische Kirchengemeinde Eschwege — Website-Relaunch

Moderner, barrierefreier und datenschutzfreundlicher Website-Relaunch für [ekeschwege.de](https://ekeschwege.de/) mit echter WordPress-/Kalender-Synchronisierung (`The Events Calendar`), allen 4 Kirchenstandorten, Lebensstationen (Kasualien), Gemeindeleben, Kirchenmusik, 4 Kitas und `.ics`-Kalenderexport.

## Schnellstart (lokal)

**Voraussetzungen:** Python 3 (keine externen Python-Pakete nötig), optional Node.js für Syntax-Checks.

```sh
# 1. Daten aus lokalem Cache (oder ohne --from-cache live von ekeschwege.de) aktualisieren
python3 scripts/sync_wp.py --from-cache

# 2. Statische Website in dist/ erzeugen
python3 src/build.py

# 3. Qualität & Links prüfen
node --check dist/site.js
python3 scripts/verify_site.py

# 4. Lokalen Webserver starten -> http://localhost:8000/
python3 -m http.server 8000 --directory dist
```

## Projektstruktur

| Pfad | Aufgabe |
|---|---|
| `AGENTS.md` | Leitfaden & Guardrails für KI-Agenten und Entwickler:innen |
| `PROJEKTSTAND.md` | Aktueller Umsetzungs- und Prüfstatus aller Abnahmeziele (Z1–Z9) |
| `docs/CONTRACT.md` | Verbindlicher Daten-, HTML-, CSS- und JS-Vertrag |
| `docs/PROJEKT_UEBERGABE.md` | Ursprüngliche Übergabe aus dem Ausgangsentwurf |
| `scripts/sync_wp.py` | Synchronisiert & normalisiert Live-Termine und Beiträge von `ekeschwege.de` |
| `scripts/verify_site.py` | Automatisierte Prüfsuite (Daten, Links, Anker, Assets, A11y, DSGVO) |
| `data/*.json` | Strukturierte, verifizierte Inhalte (Events, Beiträge, Kirchen, Kontakte, Kasualien, Angebote) |
| `src/build.py` | Modularer Python-Generator für alle 10 HTML-Seiten |
| `dist/` | Fertige, statische Website (`*.html`, `style.css`, `site.js`, `img/*.webp`, `fonts/*.woff2`) |
