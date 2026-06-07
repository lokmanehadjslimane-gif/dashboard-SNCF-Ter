# ============================================================
# ÉTAPE 3 — Exploration et nettoyage
# Fichier source : regularite-mensuelle-ter.csv
# 2 324 lignes | 31 régions | 2013 → 2026
# ============================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# ------------------------------------------------------------
# 1. CHARGEMENT
# ------------------------------------------------------------

df = pd.read_csv("regularite-mensuelle-ter.csv", sep=";")

print("=== APERÇU ===")
print(df.head(3).to_string())
print(f"\nDimensions : {df.shape}")

# Colonnes du fichier :
# date, region,
# nombre_de_trains_programmes, nombre_de_trains_ayant_circule,
# nombre_de_trains_annules, nombre_de_trains_en_retard_a_l_arrivee,
# taux_de_regularite,
# nombre_de_trains_a_l_heure_pour_un_train_en_retard_a_l_arrivee,
# commentaires


# ------------------------------------------------------------
# 2. CONVERSION DES TYPES
# ------------------------------------------------------------

# Date "2013-01" → datetime
df["date"] = pd.to_datetime(df["date"], format="%Y-%m", errors="coerce")
df["annee"] = df["date"].dt.year
df["mois"]  = df["date"].dt.month

print("\n=== TYPES ===")
print(df.dtypes)


# ------------------------------------------------------------
# 3. VALEURS MANQUANTES
# ------------------------------------------------------------

print("\n=== VALEURS MANQUANTES ===")
print(df.isnull().sum())
# → 37 lignes sans données (région Lorraine refus politique 2013)
# → 1398 lignes sans commentaires (normal, champ optionnel)


# ------------------------------------------------------------
# 4. NETTOYAGE
# ------------------------------------------------------------

# Supprimer les lignes sans taux (37 lignes Lorraine 2013)
df = df.dropna(subset=["date", "taux_de_regularite"])

# Supprimer les taux aberrants
df = df[df["taux_de_regularite"].between(0, 100)]

# Supprimer les doublons
df = df.drop_duplicates()

print(f"\nLignes après nettoyage : {len(df)} (supprimé {2324 - len(df)} lignes)")


# ------------------------------------------------------------
# 5. FEATURE ENGINEERING
# (nouvelles colonnes utiles pour la visualisation et le ML)
# ------------------------------------------------------------

# Taux d'annulation (%)
df["taux_annulation"] = (
    df["nombre_de_trains_annules"] /
    df["nombre_de_trains_programmes"] * 100
).round(2)

# Taux de retard (%)
df["taux_retard"] = (
    df["nombre_de_trains_en_retard_a_l_arrivee"] /
    df["nombre_de_trains_ayant_circule"] * 100
).round(2)

# Saison
saisons = {
    1: "Hiver", 2: "Hiver",   3: "Printemps", 4: "Printemps",
    5: "Printemps", 6: "Été", 7: "Été",        8: "Été",
    9: "Automne", 10: "Automne", 11: "Automne", 12: "Hiver"
}
df["saison"] = df["mois"].map(saisons)

print("\n=== APERÇU FINAL ===")
print(df[["date", "region", "taux_de_regularite", "taux_retard", "taux_annulation", "saison"]].head(8).to_string())


# ------------------------------------------------------------
# 6. STATISTIQUES CLÉS
# ------------------------------------------------------------

print("\n=== RÉGULARITÉ MOYENNE PAR RÉGION (pires en premier) ===")
print(df.groupby("region")["taux_de_regularite"].mean().sort_values().round(2).to_string())

print("\n=== ÉVOLUTION PAR ANNÉE ===")
print(df.groupby("annee")["taux_de_regularite"].mean().round(2).to_string())

print("\n=== PIRE MOIS PAR RÉGION ===")
idx_min = df.groupby("region")["taux_de_regularite"].idxmin()
pires = df.loc[idx_min, ["region", "date", "taux_de_regularite"]].sort_values("taux_de_regularite")
print(pires.to_string())


# ------------------------------------------------------------
# 7. VISUALISATION RAPIDE
# ------------------------------------------------------------

fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Graphique 1 : évolution temporelle
df.groupby("date")["taux_de_regularite"].mean().plot(
    ax=axes[0], color="#378ADD", marker="o", markersize=2,
    title="Évolution du taux de régularité (2013→2026)"
)
axes[0].axhline(
    y=df["taux_de_regularite"].mean(),
    color="red", linestyle="--", linewidth=1,
    label=f"Moy. {df['taux_de_regularite'].mean():.1f}%"
)
axes[0].legend(fontsize=9)
axes[0].set_ylabel("Taux (%)")
axes[0].set_xlabel("")

# Graphique 2 : classement régions
df.groupby("region")["taux_de_regularite"].mean().sort_values().plot(
    kind="barh", ax=axes[1], color="#1D9E75",
    title="Régularité moyenne par région"
)
axes[1].set_xlabel("Taux moyen (%)")

# Graphique 3 : saisonnalité
noms_mois = ["Jan","Fév","Mar","Avr","Mai","Jun","Jul","Aoû","Sep","Oct","Nov","Déc"]
mois_moy = df.groupby("mois")["taux_de_regularite"].mean()
mois_moy.index = noms_mois
mois_moy.plot(kind="bar", ax=axes[2], color="#EF9F27",
              title="Régularité par mois (saisonnalité)")
axes[2].set_ylabel("Taux moyen (%)")
axes[2].tick_params(axis="x", rotation=45)

plt.tight_layout()
plt.savefig("exploration_ter.png", dpi=150)
print("\nGraphique sauvegardé : exploration_ter.png")


# ------------------------------------------------------------
# 8. EXPORT DU FICHIER NETTOYÉ
# ------------------------------------------------------------

df.to_csv("sncf_ter_clean.csv", index=False, sep=";")
print(f"Fichier propre : sncf_ter_clean.csv ({len(df)} lignes, {len(df.columns)} colonnes)")
print("Colonnes disponibles :", df.columns.tolist())