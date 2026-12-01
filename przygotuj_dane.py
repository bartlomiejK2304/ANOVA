# ============================================================================
#  Przygotowanie danych do projektu ANOVA
#  Źródło: Kaggle – "Apartment Prices in Poland" (comiesięczne zrzuty ogłoszeń
#  sprzedaży mieszkań), pliki apartments_pl_RRRR_MM.csv
#  Próba: mieszkania z Warszawy, Krakowa, Wrocławia i Gdańska obecne w ogłoszeniach
#  na koniec każdego z czterech kwartałów (IX 2023, XII 2023, III 2024, VI 2024),
#  z tą samą powierzchnią i kompletem danych (typ budynku, odległość od centrum).
#  Uruchomienie:  python przygotuj_dane.py <folder_z_plikami_csv>
# ============================================================================

import sys
import pathlib
import numpy as np
import pandas as pd

FOLDER = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "dane_zrodlowe")

MIASTA = {"warszawa": "Warszawa", "krakow": "Kraków", "wroclaw": "Wrocław", "gdansk": "Gdańsk"}
TYPY = {"blockOfFlats": "blok", "apartmentBuilding": "apartamentowiec", "tenement": "kamienica"}
KWARTALY = {"2023_09": "III kw. 2023", "2023_12": "IV kw. 2023", "2024_03": "I kw. 2024", "2024_06": "II kw. 2024"}


def wczytaj(miesiac):
    d = pd.read_csv(FOLDER / f"apartments_pl_{miesiac}.csv").drop_duplicates("id")
    d = d[d["city"].isin(MIASTA)].copy()
    d["kwartal"] = KWARTALY[miesiac]
    return d


czesci = [wczytaj(m) for m in KWARTALY]
wszystkie = pd.concat(czesci)

# 1) oferty obecne na koniec wszystkich czterech kwartałów (to samo id)
wspolne = set.intersection(*[set(d["id"]) for d in czesci])
dane = wszystkie[wszystkie["id"].isin(wspolne)]

# 2) ta sama powierzchnia we wszystkich kwartałach (to samo mieszkanie)
pow_stala = dane.groupby("id")["squareMeters"].nunique() == 1
dane = dane[dane["id"].isin(pow_stala[pow_stala].index)]

# 3) znany typ budynku (gdy brakuje go w części zrzutów, bierzemy wartość z pozostałych)
typ = dane.groupby("id")["type"].agg(lambda x: x.dropna().iloc[0] if x.notna().any() else np.nan)
dane = dane[dane["id"].isin(typ.dropna().index)].copy()
dane["typ"] = dane["id"].map(typ).map(TYPY)
dane["miasto"] = dane["city"].map(MIASTA)
dane["cena_m2"] = dane["price"] / dane["squareMeters"]

dane = dane[["id", "kwartal", "miasto", "typ", "squareMeters", "price", "cena_m2", "centreDistance"]].rename(
    columns={"squareMeters": "powierzchnia", "price": "cena", "centreDistance": "odl_centrum"})
dane["kwartal"] = pd.Categorical(dane["kwartal"], list(KWARTALY.values()), ordered=True)
dane = dane.sort_values(["miasto", "typ", "id", "kwartal"]).reset_index(drop=True)
assert dane["odl_centrum"].notna().all()

wybor = pd.DataFrame({
    "etap": ["oferty obecne na koniec wszystkich 4 kwartałów",
             "w tym z tą samą powierzchnią we wszystkich kwartałach",
             "w tym ze znanym typem budynku (próba)"],
    "liczba mieszkań": [len(wspolne), int(pow_stala.sum()), dane["id"].nunique()]})

with pd.ExcelWriter("dane.xlsx") as zapis:
    dane.to_excel(zapis, sheet_name="Dane", index=False)
    wybor.to_excel(zapis, sheet_name="Wybór mieszkań", index=False)

print(f"Próba: {dane['id'].nunique()} mieszkań x {dane['kwartal'].nunique()} kwartały = {len(dane)} wierszy")
print(wybor.to_string(index=False))
