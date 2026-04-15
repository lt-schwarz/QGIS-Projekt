# 🌿 Wiener Grünflächen-Analyse

Eine räumliche Analyse der öffentlich zugänglichen Grünflächen in Wien, aufgeschlüsselt nach Bezirk. Das Projekt berechnet den prozentualen Grünflächenanteil jedes der 23 Wiener Bezirke auf Basis von Open Data der Stadt Wien.

---

## 📊 Ergebnisse auf einen Blick

| Kennzahl | Wert |
|---|---|
| 📈 Mittelwert | **19,44 %** |
| 📉 Median | **11,96 %** |
| 🥇 Grünster Bezirk | **Hietzing (65,15 %)** |
| 🥈 Platz 2 | **Penzing (56,99 %)** |
| 🥉 Platz 3 | **Hernals (46,49 %)** |

---

## 🗺️ Karte & Diagramm

![Grünflächenanteil pro Wiener Bezirk](final_report.png)

---

## 🔬 Methodik

Das Kernproblem bei der Berechnung von Grünflächenanteilen ist, dass **Grünflächen sich gegenseitig überlappen** können. Eine naive Berechnung würde diese Überlappungen doppelt zählen und zu unrealistischen Werten über 100 % führen.

**Lösung in zwei Schritten:**

1.  **Unary Union**: Alle Grünflächenpolygone österreichweit werden zuerst zu einem einzigen Multipolygon verschmolzen (`unary_union`). Dadurch werden alle Überlappungen aufgelöst und jede Fläche zählt nur einmal.
2.  **Intersection**: Das aufgelöste Grünflächen-Multipolygon wird mit jedem einzelnen Bezirkspolygon geschnitten. Die Schnittfläche geteilt durch die Bezirksfläche ergibt den Grünflächenanteil in Prozent.

```
Grünanteil (%) = (Fläche(Grünflächen ∩ Bezirk) / Fläche(Bezirk)) × 100
```

**Koordinatenreferenzsystem**: EPSG:31256 (MGI / Austria GK East) – metrisches System für genaue Flächenberechnungen in m².

---

## 📁 Projektstruktur

```
QGIS-Projekt/
├── spatial_analysis.py       # Schritt 1: Berechnung der Grünflächenanteile
├── final_analysis.py         # Schritt 2: Statistik + Visualisierung
├── gruenflaechen_pro_bezirk.gpkg  # Ergebnis-Layer (in QGIS öffnen)
├── gruenflaechen_style.qml   # QGIS-Style (Hellgrün → Dunkelgrün)
├── final_report.png          # Exportierte Abbildung
├── requirements.txt          # Python-Abhängigkeiten
└── .gitignore
```

**Quelldaten** (nicht im Repository, da zu groß):
-   `BEZIRKSGRENZEOGD.zip` – Bezirksgrenzen Wien (Stadt Wien Open Data)
-   `OEFFGRUENFLOGD.zip` – Öffentliche Grünflächen Wien (Stadt Wien Open Data)

---

## 🚀 Schnellstart

```bash
# Abhängigkeiten installieren
pip install -r requirements.txt

# 1. Grünflächenanteile berechnen → erzeugt gruenflaechen_pro_bezirk.gpkg
python3 spatial_analysis.py

# 2. Statistik & Grafik erstellen → erzeugt final_report.png
python3 final_analysis.py
```

---

## 🛠️ Abhängigkeiten

Siehe [requirements.txt](requirements.txt).

| Paket | Zweck |
|---|---|
| `geopandas` | Räumliche Datenverarbeitung |
| `shapely` | Geometrieoperationen (unary_union, intersection) |
| `pyogrio` | Schnelles Lesen/Schreiben von GeoPackage & Shapefile |
| `matplotlib` | Visualisierung (Karte & Diagramm) |
| `pyproj` | Koordinatentransformation |

---

## 📝 Datenquelle

Stadt Wien – [data.wien.gv.at](https://data.wien.gv.at) (CC BY 4.0)
