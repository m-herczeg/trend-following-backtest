import yfinance as yf

MARCHES = ["ES=F", "NQ=F", "ZN=F", "6E=F", "CL=F", "NG=F", "GC=F", "ZC=F"]

donnees = yf.download(MARCHES, start="2021-01-01", end="2026-11-28",
                      auto_adjust=False, progress=False, threads=False)
cours = donnees["Close"]

manquants = cours.isna().all()
if manquants.any():
    raise ValueError(f"Aucun cours reçu pour : {list(manquants[manquants].index)}")

cours = cours.dropna()
cours.to_csv("cours_futures.csv")

print(cours.tail())
print(f"{len(cours)} jours de bourse, {len(cours.columns)} marchés")