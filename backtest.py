import numpy as np
import pandas as pd

CIBLE_VOL = 0.10

cours = pd.read_csv("cours_futures.csv", index_col="Date", parse_dates=True)
rendements = cours.pct_change()

# 1. Le signal : +1 si la tendance monte, -1 si elle baisse
moyenne_courte = cours.rolling(50).mean()
moyenne_longue = cours.rolling(200).mean()
signal = np.sign(moyenne_courte - moyenne_longue)

# 2. La taille : chaque marché vise 10 % de volatilité
volatilite = rendements.rolling(60).std() * 252 ** 0.5
position = signal * CIBLE_VOL / volatilite

# 3. Le rendement du portefeuille, sans tricher
rendement_honnete = (position.shift(1) * rendements).mean(axis=1).dropna()

# 4. La même chose en trichant, pour comparer
rendement_triche = (position * rendements).mean(axis=1).dropna()


def resume(nom, r):
    rendement_annuel = r.mean() * 252 * 100
    volatilite_annuelle = r.std() * 252 ** 0.5 * 100
    print(f"{nom} : rendement {rendement_annuel:.1f} % par an, volatilité {volatilite_annuelle:.1f} %")


resume("Honnête", rendement_honnete)
resume("Triche ", rendement_triche)

print("Position moyenne en valeur absolue (fois le capital) :")
print(position.abs().mean().round(2))