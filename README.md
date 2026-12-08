# Interaktive QM-Übungen

Eine webbasierte Anwendung für interaktive Gruppenübungen im Qualitätsmanagement. Entwickelt mit Python und Streamlit; Supabase speichert Gruppen, Sitzungen und Versuchsergebnisse.

## Übungen

- **Farbmischung:** RGB-Werte über drei Schieberegler einstellen und die Übereinstimmung mit einer Zielfarbe bewerten. Die Mischfarbe und der Ähnlichkeitswert werden erst nach Bestätigung des Versuchs angezeigt.
- **3D-Druckoptimierung:** Düsentemperatur, Druckgeschwindigkeit und Schichthöhe bei fest vorgegebenem Druckmaterial PLA einstellen. Die Anwendung berechnet einen vereinfachten Qualitätswert, Warping, Layer Shifting und Schichtanzahl und visualisiert den Würfel in 3D.

Die Farbmischung besteht aus zwei Runden: vor und nach der DOE-Analyse. Die 3D-Druckoptimierung besteht aus einer Runde.

Jede Runde dauert **6 Minuten**. Pro Gruppe sind **acht Versuche je Runde** möglich. Nach Abschluss der zweiten Farbmischungsrunde können die optimalen RGB-Werte der Zielfarbe durch den Administrator angezeigt werden.

## Funktionen

- Anmeldung der Studierendengruppen mit individuellem Gruppencode
- Administrationsbereich zur Gruppen- und Übungsverwaltung
- Steuerung der Übungsrunden und Vorbereitung neuer Sitzungen
- Manuelle Aktivierung der RGB-Hilfestellung
- Vergleich der besten Gruppenergebnisse beider Farbmischungsrunden mit Diagrammen und Differenzen in Prozentpunkten
- Vergleich der besten Qualitätsergebnisse bei der 3D-Druckoptimierung
- Automatische Aktualisierung der Ergebnisübersicht und Anzeige der Versuchsdetails
- Speicherung der Ergebnisse in Supabase; frühere Sitzungen bleiben erhalten

## Technologien

Python, Streamlit, Supabase, Plotly, Pandas und NumPy.

## Lokale Installation und Start

### Voraussetzungen

- Python 3.12
- Git
- Supabase-Projekt mit gültigen Zugangsdaten

### Repository herunterladen

```bash
git clone https://github.com/eyadalahmad/interactive-qm-exercises.git
cd interactive-qm-exercises
```

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Supabase-Konfiguration

Im Projektverzeichnis muss die Datei `.streamlit/secrets.toml` mit den benötigten Zugangsdaten erstellt werden:

```toml
SUPABASE_URL = "YOUR_SUPABASE_URL"
SUPABASE_KEY = "YOUR_SUPABASE_KEY"
ADMIN_PASSWORD = "YOUR_ADMIN_PASSWORD"
```

Für den lokalen Betrieb wird ein entsprechend eingerichtetes Supabase-Projekt mit den erforderlichen Tabellen und Datenbankfunktionen benötigt.

**Diese Datei darf nicht in Git veröffentlicht werden.**

### Anwendung starten

Unter Linux und Windows:

```bash
streamlit run app.py
```

Nach dem Start ist die Anwendung standardmäßig im Browser erreichbar:

http://localhost:8501

## Bereitstellung

Die Anwendung wird über GitHub und Streamlit Community Cloud bereitgestellt. Studierende können sie über einen Link bzw. QR-Code auf ihren eigenen Geräten öffnen.

[Anwendung öffnen](https://interactive-qm-exercises.streamlit.app/)

## Hinweis

Die 3D-Drucksimulation verwendet ein vereinfachtes Modell für Lehrzwecke und ist keine physikalisch genaue Prozesssimulation.
