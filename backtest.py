import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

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

def appliquer_tampon(cible, seuil):
    position_tamponnee = cible.copy()
    for marche in cible.columns:
        actuelle = 0.0
        valeurs = []
        for valeur_cible in cible[marche]:
            if pd.isna(valeur_cible):
                valeurs.append(valeur_cible)
                continue
            if abs(valeur_cible - actuelle) > seuil * abs(valeur_cible):
                actuelle = valeur_cible
            valeurs.append(actuelle)
        position_tamponnee[marche] = valeurs
    return position_tamponnee
resume("Honnête", rendement_honnete)
resume("Triche ", rendement_triche)

print("Position moyenne en valeur absolue (fois le capital) :")
print(position.abs().mean().round(2))

# 5. Les coûts d'exécution
TICK = {"ES=F": 0.25, "NQ=F": 0.25, "ZN=F": 1 / 64, "6E=F": 0.00005,
        "CL=F": 0.01, "NG=F": 0.001, "GC=F": 0.10, "ZC=F": 0.25}
ROLLS_PAR_AN = {"ES=F": 4, "NQ=F": 4, "ZN=F": 4, "6E=F": 4,
                "CL=F": 12, "NG=F": 12, "GC=F": 6, "ZC=F": 5}

tick_en_pct = pd.Series(TICK) / cours
rotation = position.diff().abs()

print("Rotation annuelle (fois le capital) :")
print((rotation.mean() * 252).round(1))

rendement_brut = position.shift(1) * rendements

for ticks in [0, 1, 2, 3]:
    cout_trades = rotation * tick_en_pct * ticks
    cout_rolls = position.abs() * tick_en_pct * ticks * 2 * pd.Series(ROLLS_PAR_AN) / 252
    rendement_net = (rendement_brut - cout_trades - cout_rolls).mean(axis=1).dropna()
    resume(f"Net, {ticks} tick(s)", rendement_net)

# 6. Le tampon : ne réajuster que si l'écart dépasse 20 % de la cible
position_tampon = appliquer_tampon(position, 0.20)
rotation_tampon = position_tampon.diff().abs()
print(f"Rotation moyenne sans tampon : {(rotation.mean() * 252).mean():.1f}")
print(f"Rotation moyenne avec tampon : {(rotation_tampon.mean() * 252).mean():.1f}")

rendement_brut_tampon = position_tampon.shift(1) * rendements
cout_trades = rotation_tampon * tick_en_pct * 3
cout_rolls = position_tampon.abs() * tick_en_pct * 3 * 2 * pd.Series(ROLLS_PAR_AN) / 252
rendement_net_tampon = (rendement_brut_tampon - cout_trades - cout_rolls).mean(axis=1).dropna()
resume("Net, 3 ticks, avec tampon", rendement_net_tampon)

# 7. Les statistiques de performance
def statistiques(r):
    rendement = r.mean() * 252
    volatilite_an = r.std() * 252 ** 0.5
    valeur = (1 + r).cumprod()
    drawdown = valeur / valeur.cummax() - 1
    return {
        "Rendement annuel (%)": rendement * 100,
        "Volatilité (%)": volatilite_an * 100,
        "Sharpe": rendement / volatilite_an,
        "Drawdown max (%)": drawdown.min() * 100,
    }


rendement_net_3_ticks = (rendement_brut - rotation * tick_en_pct * 3
                         - position.abs() * tick_en_pct * 3 * 2 * pd.Series(ROLLS_PAR_AN) / 252
                         ).mean(axis=1).dropna()

tableau = pd.DataFrame({
    "Brut": statistiques(rendement_honnete),
    "Net 3 ticks": statistiques(rendement_net_3_ticks),
    "Net 3 ticks + tampon": statistiques(rendement_net_tampon),
    "ES achat-conservation": statistiques(rendements["ES=F"][rendement_honnete.index]),
})
print(tableau.round(2))

# 8. La performance par année
par_annee = (1 + rendement_net_tampon).groupby(rendement_net_tampon.index.year).prod() - 1
print("Performance nette par année (%) :")
print((par_annee * 100).round(1))

# 9. Les graphiques
valeur_brute = (1 + rendement_honnete).cumprod()
valeur_nette = (1 + rendement_net_tampon).cumprod()

plt.figure(figsize=(11, 5))
plt.plot(valeur_brute, label="Brut")
plt.plot(valeur_nette, label="Net (3 ticks, avec tampon)")
plt.title("Suivi de tendance sur 8 futures : valeur de 1 dollar investi")
plt.ylabel("Valeur")
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("performance.png")
plt.show()

contribution = rendement_brut.mean() * 252 * 100 / len(rendement_brut.columns)
contribution.sort_values().plot(kind="barh", figsize=(9, 5), color="steelblue")
plt.title("Contribution annuelle de chaque marché au rendement brut (%)")
plt.axvline(0, color="black", linewidth=0.8)
plt.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("contribution_marches.png")
plt.show()