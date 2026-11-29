import pandas as pd

pd.set_option("display.width", 200)

cours = pd.read_csv("cours_futures.csv", index_col="Date", parse_dates=True)

# 1. Rendements journaliers
rendements = cours.pct_change().dropna()

# 2. Volatilité annualisée
volatilite = rendements.std() * 252 ** 0.5 * 100
print("Volatilité annualisée (%) :")
print(volatilite.sort_values().round(1))

# 3. Corrélations entre marchés
print("Corrélations des rendements journaliers :")
print(rendements.corr().round(2))