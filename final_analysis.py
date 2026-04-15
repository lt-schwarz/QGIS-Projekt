import geopandas as gpd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as pe
import numpy as np

# ── 1. Daten laden ────────────────────────────────────────────────────────────
print("Lade GeoPackage …")
gdf = gpd.read_file('gruenflaechen_pro_bezirk.gpkg')

# Bezirksname und Prozentwert
name_col = 'NAMEK'   # z.B. "Innere Stadt"
pct_col  = 'green_prc'

gdf = gdf.sort_values(pct_col, ascending=False).reset_index(drop=True)

# ── 2. Statistische Zusammenfassung ──────────────────────────────────────────
mean_val   = gdf[pct_col].mean()
median_val = gdf[pct_col].median()
top3       = gdf[[name_col, pct_col]].head(3)

print("\n──── Statistische Zusammenfassung ────")
print(f"  Mittelwert : {mean_val:.2f} %")
print(f"  Median     : {median_val:.2f} %")
print(f"  Top-3 Bezirke:")
for _, row in top3.iterrows():
    print(f"    {row[name_col]:<25} {row[pct_col]:.2f} %")
print("──────────────────────────────────────\n")

# ── 3. Abbildung erstellen ────────────────────────────────────────────────────
fig, (ax_map, ax_bar) = plt.subplots(
    1, 2,
    figsize=(18, 10),
    gridspec_kw={'width_ratios': [1.2, 1]}
)
fig.patch.set_facecolor('#1a1a2e')          # dunkler Hintergrund

for ax in (ax_map, ax_bar):
    ax.set_facecolor('#1a1a2e')

# ── Choroplethenkarte ─────────────────────────────────────────────────────────
gdf_map = gdf.to_crs(epsg=4326)            # WGS84 für Darstellung

gdf_map.plot(
    column=pct_col,
    cmap='YlGn',
    linewidth=0.6,
    edgecolor='#2a2a4a',
    ax=ax_map,
    legend=True,
    legend_kwds={
        'label': 'Grünflächenanteil (%)',
        'orientation': 'horizontal',
        'fraction': 0.04,
        'pad': 0.04,
        'shrink': 0.8,
    }
)

# Bezirksnummern einzeichnen (kleine Labels)
for _, row in gdf_map.iterrows():
    cx = row.geometry.centroid.x
    cy = row.geometry.centroid.y
    ax_map.text(
        cx, cy,
        str(int(row['BEZ'])) if not np.isnan(float(row['BEZ'])) else '',
        fontsize=6.5, ha='center', va='center',
        color='white', fontweight='bold',
        path_effects=[pe.withStroke(linewidth=1.5, foreground='#1a1a2e')]
    )

ax_map.set_title('Grünflächenanteil pro Wiener Bezirk', color='white',
                  fontsize=14, fontweight='bold', pad=12)
ax_map.axis('off')

# Colorbar-Styling
cbar = fig.axes[-1]
cbar.tick_params(colors='#cccccc', labelsize=8)
cbar.set_xlabel('Grünflächenanteil (%)', color='#cccccc', fontsize=9)

# ── Horizontales Balkendiagramm ───────────────────────────────────────────────
# Aufsteigend für Balkendiagramm (höchster Wert oben)
gdf_bar = gdf.sort_values(pct_col, ascending=True).reset_index(drop=True)

# Farbskala identisch zur Karte
ylgn = plt.cm.get_cmap('YlGn')
norm = plt.Normalize(gdf_bar[pct_col].min(), gdf_bar[pct_col].max())
colors = [ylgn(norm(v)) for v in gdf_bar[pct_col]]

bars = ax_bar.barh(
    gdf_bar[name_col],
    gdf_bar[pct_col],
    color=colors,
    edgecolor='#2a2a4a',
    linewidth=0.5,
    height=0.75
)

# Wert-Labels an den Balken
for bar, val in zip(bars, gdf_bar[pct_col]):
    ax_bar.text(
        val + 0.4, bar.get_y() + bar.get_height() / 2,
        f'{val:.1f}%',
        va='center', ha='left',
        color='#e0e0e0', fontsize=7.5
    )

# Referenzlinien für Mean und Median
ax_bar.axvline(mean_val,   color='#ffd700', linewidth=1.2, linestyle='--',
               label=f'Mittelwert: {mean_val:.1f}%')
ax_bar.axvline(median_val, color='#00cfff', linewidth=1.2, linestyle=':',
               label=f'Median: {median_val:.1f}%')

ax_bar.legend(loc='lower right', fontsize=8, facecolor='#2a2a4a',
               labelcolor='white', edgecolor='#555')

ax_bar.set_xlabel('Grünflächenanteil (%)', color='#cccccc', fontsize=10)
ax_bar.set_title('Bezirke sortiert nach Grünanteil', color='white',
                  fontsize=13, fontweight='bold', pad=12)
ax_bar.tick_params(colors='#cccccc', labelsize=8)
ax_bar.xaxis.set_major_formatter(mtick.FormatStrFormatter('%.0f%%'))
ax_bar.spines[['top', 'right']].set_visible(False)
for spine in ax_bar.spines.values():
    spine.set_edgecolor('#555')
ax_bar.set_xlim(0, gdf_bar[pct_col].max() * 1.15)

# ── Titel & Footer ────────────────────────────────────────────────────────────
fig.suptitle(
    'Öffentliche Grünflächen in Wien – Analyse nach Bezirk',
    color='white', fontsize=17, fontweight='bold', y=0.98
)
fig.text(
    0.5, 0.01,
    'Datenquelle: Stadt Wien Open Data (BEZIRKSGRENZEOGD, OEFFGRUENFLOGD) · Methode: Unary Union + Intersection',
    ha='center', color='#888888', fontsize=7.5
)

plt.tight_layout(rect=[0, 0.03, 1, 0.96])
output = 'final_report.png'
plt.savefig(output, dpi=150, bbox_inches='tight', facecolor=fig.get_facecolor())
print(f"Grafik gespeichert: {output}")
