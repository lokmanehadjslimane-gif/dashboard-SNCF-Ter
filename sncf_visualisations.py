# ============================================================
# ÉTAPE 4 — Visualisations interactives avec Plotly
# Fichier source : sncf_ter_clean.csv (généré par etape3)
# ============================================================
# pip install plotly
# ============================================================
 
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
 
# ------------------------------------------------------------
# 0. CHARGEMENT
# ------------------------------------------------------------
 
df = pd.read_csv("sncf_ter_clean.csv", sep=";")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
 
REGIONS_ACTUELLES = [
    "Grand Est", "Bourgogne-Franche-Comté", "Normandie",
    "Hauts-de-France", "Auvergne-Rhône-Alpes", "Occitanie",
    "Nouvelle Aquitaine", "Centre Val-de-Loire",
    "Loire Océan", "Sud Azur", "Etoile Amiens",
    "Pays-de-la-Loire", "Bretagne"
]
# Filtrer uniquement les régions post-réforme (plus lisible)
df_recent = df[df["region"].isin(REGIONS_ACTUELLES)]
 
 
# ------------------------------------------------------------
# 1. ÉVOLUTION TEMPORELLE GLOBALE
# ------------------------------------------------------------
 
df_temps = df.groupby("date")["taux_de_regularite"].mean().reset_index()
df_temps["taux_de_regularite"] = df_temps["taux_de_regularite"].round(2)
 
fig1 = px.line(
    df_temps,
    x="date",
    y="taux_de_regularite",
    title="Taux de régularité moyen des TER (2013 → 2026)",
    labels={"date": "Date", "taux_de_regularite": "Taux de régularité (%)"},
    markers=True,
    color_discrete_sequence=["#378ADD"]
)
# Ligne de moyenne globale
moy = df["taux_de_regularite"].mean()
fig1.add_hline(
    y=moy, line_dash="dash", line_color="red",
    annotation_text=f"Moyenne : {moy:.1f}%",
    annotation_position="bottom right"
)
fig1.update_layout(
    hovermode="x unified", plot_bgcolor="white",
    paper_bgcolor="white", title_font_size=16
)
fig1.update_xaxes(showgrid=True, gridcolor="#f0f0f0")
fig1.update_yaxes(showgrid=True, gridcolor="#f0f0f0", range=[80, 100])
fig1.write_html("graphique_1_evolution.html")
print("Sauvegardé : graphique_1_evolution.html")
 
 
# ------------------------------------------------------------
# 2. CLASSEMENT DES RÉGIONS (régions actuelles)
# ------------------------------------------------------------
 
df_region = (
    df_recent.groupby("region")["taux_de_regularite"]
    .mean().reset_index()
    .sort_values("taux_de_regularite")
)
df_region["taux_de_regularite"] = df_region["taux_de_regularite"].round(2)
 
fig2 = px.bar(
    df_region,
    x="taux_de_regularite",
    y="region",
    orientation="h",
    title="Taux de régularité moyen par région (régions actuelles)",
    labels={"taux_de_regularite": "Taux moyen (%)", "region": "Région"},
    color="taux_de_regularite",
    color_continuous_scale=["#E24B4A", "#FAC775", "#1D9E75"],
    range_color=[85, 97]
)
fig2.update_layout(
    plot_bgcolor="white", paper_bgcolor="white",
    coloraxis_showscale=False, title_font_size=16
)
fig2.write_html("graphique_2_regions.html")
print("Sauvegardé : graphique_2_regions.html")
 
 
# ------------------------------------------------------------
# 3. HEATMAP — SAISONNALITÉ PAR MOIS ET RÉGION
# ------------------------------------------------------------
 
noms_mois = ["Jan","Fév","Mar","Avr","Mai","Jun",
             "Jul","Aoû","Sep","Oct","Nov","Déc"]
 
df_heat = df_recent.groupby(["region", "mois"])["taux_de_regularite"].mean().reset_index()
df_pivot = df_heat.pivot(index="region", columns="mois", values="taux_de_regularite").round(2)
df_pivot.columns = noms_mois[:df_pivot.shape[1]]
 
fig3 = px.imshow(
    df_pivot,
    title="Heatmap : régularité par région et par mois",
    labels=dict(x="Mois", y="Région", color="Taux (%)"),
    color_continuous_scale="RdYlGn",
    aspect="auto",
    zmin=85, zmax=98
)
fig3.update_layout(title_font_size=16)
fig3.write_html("graphique_3_heatmap.html")
print("Sauvegardé : graphique_3_heatmap.html")
 
 
# ------------------------------------------------------------
# 4. ÉVOLUTION PAR RÉGION (multi-lignes interactif)
# ------------------------------------------------------------
 
df_region_temps = (
    df_recent.groupby(["date", "region"])["taux_de_regularite"]
    .mean().reset_index()
)
df_region_temps["taux_de_regularite"] = df_region_temps["taux_de_regularite"].round(2)
 
fig4 = px.line(
    df_region_temps,
    x="date",
    y="taux_de_regularite",
    color="region",
    title="Évolution par région (cliquer sur la légende pour filtrer)",
    labels={"date": "Date", "taux_de_regularite": "Taux (%)", "region": "Région"},
)
fig4.update_layout(
    hovermode="x unified", plot_bgcolor="white",
    paper_bgcolor="white", title_font_size=16
)
fig4.write_html("graphique_4_regions_temps.html")
print("Sauvegardé : graphique_4_regions_temps.html")
 
 
# ------------------------------------------------------------
# 5. DASHBOARD FINAL — 4 GRAPHIQUES EN 1
# ------------------------------------------------------------
 
fig_dash = make_subplots(
    rows=2, cols=2,
    subplot_titles=(
        "Évolution temporelle globale",
        "Classement des régions",
        "Heatmap saisonnalité",
        "Distribution du taux de régularité"
    ),
    vertical_spacing=0.15,
    horizontal_spacing=0.1
)
 
# Panel 1 : ligne temporelle
fig_dash.add_trace(
    go.Scatter(
        x=df_temps["date"],
        y=df_temps["taux_de_regularite"],
        mode="lines", line=dict(color="#378ADD"),
        name="Taux moyen"
    ), row=1, col=1
)
fig_dash.add_hline(
    y=moy, line_dash="dash", line_color="red",
    row=1, col=1
)
 
# Panel 2 : barres régions
fig_dash.add_trace(
    go.Bar(
        x=df_region["taux_de_regularite"],
        y=df_region["region"],
        orientation="h",
        marker_color="#1D9E75",
        name="Régularité"
    ), row=1, col=2
)
 
# Panel 3 : heatmap
fig_dash.add_trace(
    go.Heatmap(
        z=df_pivot.values,
        x=df_pivot.columns.tolist(),
        y=df_pivot.index.tolist(),
        colorscale="RdYlGn",
        zmin=85, zmax=98,
        showscale=False,
        name="Heatmap"
    ), row=2, col=1
)
 
# Panel 4 : histogramme distribution
fig_dash.add_trace(
    go.Histogram(
        x=df["taux_de_regularite"].round(1),
        nbinsx=40,
        marker_color="#378ADD",
        name="Distribution"
    ), row=2, col=2
)
 
fig_dash.update_layout(
    height=750,
    title_text="Dashboard TER SNCF — Analyse de la régularité (2013→2026)",
    title_font_size=18,
    showlegend=False,
    plot_bgcolor="white",
    paper_bgcolor="white"
)
fig_dash.write_html("dashboard_sncf_ter.html")
print("\nDashboard complet : dashboard_sncf_ter.html")
print("Ouvre ce fichier dans ton navigateur !")