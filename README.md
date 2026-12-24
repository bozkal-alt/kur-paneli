# Kur Paneli

Dolar, euro, sterlin, İsviçre frangı ve gram altının TL karşılığını gösteren, GitHub Actions ile her gün güncellenen sayfa. Portföy bölümü miktar ve alış kurundan kâr/zarar hesaplar.

## Yayına alma
1. Repoda **Settings → Pages → Source: GitHub Actions** seçin.
2. **Actions** sekmesinden "Kurları güncelle ve yayınla" iş akışını bir kez çalıştırın.

## Yerelde çalıştırma
```bash
python3 scripts/update.py && python3 -m http.server
```
Ardından http://localhost:8000 adresini açın.

## Notlar
- Kaynak: npm'deki `@fawazahmed0/currency-api` paketi. Değerler göstergedir; TCMB veya banka fiyatı değildir.
- Gram altın, ons fiyatından hesaplanır (ons / 31,1035); kuyumcu fiyatından farklı olabilir.
- Portföy yalnızca tarayıcıda (localStorage) tutulur, repoya yazılmaz.
