Projekt 2 – ANOVA wieloczynnikowa, ANOVA z powtarzanymi pomiarami, ANCOVA
Cena za m² mieszkań: Warszawa, Kraków, Wrocław, Gdańsk (Kaggle: Apartment Prices in Poland)

Próba: 270 mieszkań obecnych w ogłoszeniach na koniec 4 kwartałów (IX 2023, XII 2023, III 2024, VI 2024),
z tą samą powierzchnią i znanym typem budynku. Te same mieszkania we wszystkich analizach:
  ANOVA wieloczynnikowa (miasto × typ budynku) – III kw. 2023
  ANOVA z powtarzanymi pomiarami (kwartał × miasto) – 4 kwartały
  ANCOVA (miasto, typ budynku, odległość od centrum) – II kw. 2024

Pliki:
  raport.pdf / raport.html   – sprawozdanie
  analiza_anova.ipynb        – obliczenia (notebook z wynikami)
  dane.xlsx                  – arkusz "Dane" (270 mieszkań x 4 kwartały = 1080 wierszy), "Wybór mieszkań"
  przygotuj_dane.py          – budowa dane.xlsx z plików apartments_pl_RRRR_MM.csv
  generuj_raport.py          – notebook -> raport.html i raport.pdf

Uruchomienie:
  pip install pandas numpy scipy statsmodels pingouin matplotlib openpyxl "nbconvert[webpdf]" playwright
  python przygotuj_dane.py <folder_z_csv>     (opcjonalnie – dane.xlsx jest już dołączony)
  python generuj_raport.py
